from langgraph.graph import StateGraph, START, END
from langgraph.checkpoint.memory import MemorySaver
from langchain_groq import ChatGroq
from typing import TypedDict, List, Dict, Any, Literal
from dotenv import load_dotenv
import os
import glob


load_dotenv(override=True)
os.environ['GROQ_API_KEY'] = os.getenv("GROQ_API_KEY")

print(os.environ['GROQ_API_KEY'])

groq_llm = ChatGroq(
    model="llama-3.1-8b-instant"
)

class AgentState(TypedDict):
    problem_statement_path: str
    problem_statement: str
    functionalities: List[str]
    programs_folder: str
    programs: Dict[str, str]  # program_name -> program_code
    current_program_name: str  # Added: tracks current program being processed
    current_program_code: str  # Added: stores current program code
    processed_programs: List[str]  # Added: tracks which programs have been processed
    results: List[Dict[str, Any]] 
    ranks: Dict[str, int]
    ranked_programs: List[Dict[str, Any]]
    status: Literal["reading", "evaluating", "finished"]  # Added: tracks workflow status



# Node-1: Read problem statement
def readProblemStatement(state: AgentState) -> AgentState:
    """This Node reads the problem statement from the text file"""
    problem_statement = ""
    with open(state['problem_statement_path'], "r", encoding="UTF-8") as f:
        problem_statement = f.read()
        
    print("Read Problem Statement:", problem_statement)
    state['problem_statement'] = problem_statement
    state['status'] = "reading"
    return state

# Node-2: Extract functionalities
def extractFunctionalities(state: AgentState) -> AgentState:
    """This node extracts the functionalities from the given problem statement"""
    problem_statement = state['problem_statement']
    
    prompt = (
        "Extract a detailed list of unique atomic functionalities "
        f"from the following problem statement:\n{problem_statement}\n\n"
        "Return as a numbered list."
    )
    
    response = groq_llm.invoke(prompt)
    state['functionalities'] = response.content
    return state

# Node-3: Initialize programs list and start processing
def initialize_programs(state: AgentState) -> AgentState:
    """Initialize the list of programs to process"""
    programs_folder = state['programs_folder']
    py_files = glob.glob(os.path.join(programs_folder, "*.py"))
    
    # Store all program names
    program_names = [os.path.basename(f) for f in py_files]
    state['processed_programs'] = []
    state['results'] = []
    
    print(f"Found {len(program_names)} programs to process: {program_names}")
    
    # If no programs found, skip to ranking
    if not program_names:
        state['status'] = "finished"
        return state
    
    # Start with first program
    state['status'] = "reading"
    return state

# Node-4: Read next program
def read_next_program(state: AgentState) -> AgentState:
    """Read the next unprocessed program from the folder"""
    programs_folder = state['programs_folder']
    py_files = glob.glob(os.path.join(programs_folder, "*.py"))
    program_names = [os.path.basename(f) for f in py_files]
    
    # Find next unprocessed program
    unprocessed = [name for name in program_names if name not in state['processed_programs']]
    
    if not unprocessed:
        # All programs processed, move to ranking
        state['status'] = "finished"
        return state
    
    # Read next program
    next_program = unprocessed[0]
    file_path = os.path.join(programs_folder, next_program)
    
    try:
        with open(file_path, "r", encoding="UTF-8") as f:
            program_code = f.read()
        
        state['current_program_name'] = next_program
        state['current_program_code'] = program_code
        state['status'] = "evaluating"
        print(f"Reading program: {next_program}")
        
    except Exception as e:
        print(f"Error reading {next_program}: {e}")
        state['processed_programs'].append(next_program)
        state['status'] = "reading"  # Try next program
    
    return state

# Node-5: Evaluate current program
def evaluate_current_program(state: AgentState) -> AgentState:
    """Evaluate the current program against functionalities"""
    program_name = state['current_program_name']
    program_code = state['current_program_code']
    functionalities = state['functionalities']
    
    print(f"Evaluating program: {program_name}")
    
    try:
        coverage = evaluate_coverage(groq_llm, program_code, functionalities)
        
        # Add result
        result = {
            "program_name": program_name,
            "program_index": len(state['results']),
            "coverage": coverage
        }
        state['results'].append(result)
        
        # Mark as processed
        state['processed_programs'].append(program_name)
        print(f"Completed evaluation of: {program_name}")
        
    except Exception as e:
        print(f"Error evaluating {program_name}: {e}")
        # Mark as processed even if evaluation failed
        state['processed_programs'].append(program_name)
    
    # Move back to reading next program
    state['status'] = "reading"
    return state

# Helper function to evaluate coverage
def evaluate_coverage(llm, program: str, functionalities: List[str]) -> List[Dict[str, Any]]:
    """Evaluate how well a program covers the required functionalities"""
    prompt = (
        "You are a code analysis expert. Analyze the following Python program against the required functionalities.\n\n"
        "Python Program:\n"
        f"{program}\n\n"
        "Required Functionalities:\n"
        + "\n".join(f"{i+1}. {f}" for i, f in enumerate(functionalities)) +
        "\n\n"
        "For each functionality, determine if the program covers it (1 for covered, 0 for not covered) and provide a brief explanation.\n\n"
        "IMPORTANT: Respond ONLY with valid JSON in this exact format:\n"
        "[\n"
        "  {\"functionality\": \"functionality description\", \"covered\": 1, \"explanation\": \"brief explanation\"},\n"
        "  {\"functionality\": \"functionality description\", \"covered\": 0, \"explanation\": \"brief explanation\"}\n"
        "]\n\n"
        "Do not include any other text, just the JSON array."
    )
    
    try:
        response = llm.invoke(prompt)
        response_content = response.content.strip()
        
        # Try to extract JSON if the response contains extra text
        import json
        import re
        
        # Look for JSON array in the response
        json_match = re.search(r'\[.*\]', response_content, re.DOTALL)
        if json_match:
            json_str = json_match.group(0)
            coverage_data = json.loads(json_str)
        else:
            # If no JSON array found, try to parse the entire response
            coverage_data = json.loads(response_content)
        
        # Validate the structure
        if not isinstance(coverage_data, list):
            raise ValueError("Response is not a list")
        
        # Ensure each item has required fields
        for item in coverage_data:
            if not isinstance(item, dict) or 'functionality' not in item or 'covered' not in item:
                raise ValueError("Invalid item structure")
            if 'explanation' not in item:
                item['explanation'] = "No explanation provided"
        
        print(f"Successfully parsed coverage data: {len(coverage_data)} items")
        return coverage_data
        
    except json.JSONDecodeError as e:
        print(f"JSON parsing error: {e}")
        print(f"Raw response: {response.content[:200]}...")
        # Return default coverage if parsing fails
        return [{"functionality": f, "covered": 0, "explanation": "JSON parsing failed"} for f in functionalities]
    except Exception as e:
        print(f"Error evaluating coverage: {e}")
        # Return default coverage if evaluation fails
        return [{"functionality": f, "covered": 0, "explanation": "Evaluation failed"} for f in functionalities]
    
    
# Node-6: Rank programs by total coverage
def rank_programs(state: AgentState) -> AgentState:
    """Rank programs by total coverage score"""
    results = state['results']
    print("Final Results:", results)
    
    scores = []
    for res in results:
        try:
            score = sum(item.get("covered", 0) for item in res["coverage"])
            scores.append({
                "program_name": res["program_name"],
                "program_index": res["program_index"],
                "score": score
            })
        except Exception as e:
            print(f"Error calculating score for {res.get('program_name', 'unknown')}: {e}")
    
    ranked = sorted(scores, key=lambda x: -x["score"])
    state['ranked_programs'] = ranked
    print(f"Ranked programs: {ranked}")
    return state

# Router function to decide next step
def router(state: AgentState) -> Literal["read_next", "evaluate", "rank", "end"]:
    """Route to next node based on current status"""
    if state['status'] == "reading":
        # Check if there are more programs to read
        programs_folder = state['programs_folder']
        py_files = glob.glob(os.path.join(programs_folder, "*.py"))
        program_names = [os.path.basename(f) for f in py_files]
        unprocessed = [name for name in program_names if name not in state['processed_programs']]
        
        if unprocessed:
            return "read_next"
        else:
            return "rank"
    
    elif state['status'] == "evaluating":
        return "evaluate"
    
    elif state['status'] == "finished":
        return "end"
    
    return "end"

# Create the workflow graph
def create_workflow():
    workflow = StateGraph(AgentState)
    
    # Add nodes
    workflow.add_node("read_problem", readProblemStatement)
    workflow.add_node("extract_funcs", extractFunctionalities)
    workflow.add_node("init_programs", initialize_programs)
    workflow.add_node("read_next", read_next_program)
    workflow.add_node("evaluate", evaluate_current_program)
    workflow.add_node("rank", rank_programs)
    
    # Define the flow with conditional routing
    workflow.set_entry_point("read_problem")
    workflow.add_edge("read_problem", "extract_funcs")
    workflow.add_edge("extract_funcs", "init_programs")
    
    # Add conditional edges for the loop
    workflow.add_conditional_edges(
        "init_programs",
        router,
        {
            "read_next": "read_next",
            "rank": "rank",
            "end": END
        }
    )
    
    workflow.add_conditional_edges(
        "read_next",
        router,
        {
            "read_next": "read_next",
            "evaluate": "evaluate",
            "rank": "rank",
            "end": END
        }
    )
    
    workflow.add_conditional_edges(
        "evaluate",
        router,
        {
            "read_next": "read_next",
            "evaluate": "evaluate",
            "rank": "rank",
            "end": END
        }
    )
    
    workflow.add_edge("rank", END)
    
    return workflow.compile()

# Example usage
if __name__ == "__main__":
    # Initialize state
    initial_state = {
        "problem_statement_path": "problemStatement.txt",  # Path to your problem statement file
        "programs_folder": "programs/",           # Path to folder containing Python files
        "problem_statement": "",
        "functionalities": [],
        "programs": {},
        "current_program_name": "",
        "current_program_code": "",
        "processed_programs": [],
        "results": [],
        "ranks": {},
        "ranked_programs": [],
        "status": "reading"
    }
    
    # Run the workflow
    workflow = create_workflow()
    final_state = workflow.invoke(initial_state)
    
    print("\nFinal Results:")
    print(f"Problem: {final_state['problem_statement'][:100]}...")
    print(f"Functionalities: {final_state['functionalities']}")
    print(f"Programs evaluated: {len(final_state['results'])}")
    print(f"Top ranked program: {final_state['ranked_programs'][0] if final_state['ranked_programs'] else 'None'}")