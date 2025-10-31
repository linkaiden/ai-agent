import os, sys
from google import genai
from google.genai import types # type: ignore
from dotenv import load_dotenv # type: ignore

from prompts import system_prompt
from functions.call_function import available_functions, call_function
from config import max_iters
def main():
    load_dotenv()

    #verbose shows prompt & response tokens when included in sys.args 
    verbose = "--verbose" in sys.argv
    args = []
    for arg in sys.argv[1:]:
        if not arg.startswith("--"):
            args.append(arg)
    
    if not args:
        print("AI Code Assistant\n")
        print('Usage: python main.py "your prompt message" [--verbose]')
        print('Example: python main.py "How would you use sys.argv in python?" --verbose')
        sys.exit(1)    

    api_key = os.environ.get("GEMINI_API_KEY")
    client = genai.Client(api_key=api_key)
    user_prompt = " ".join(args)
    
    if verbose:
        print(f"User prompt: {user_prompt}")
        
    messages = [
        types.Content(role="user", parts=[types.Part(text=user_prompt)]),
    ]
    
    iters = 0
    while True:
        iters += 1
        if iters > max_iters:
            print(f"Maximum iterations {max_iters} reached.")
            sys.exit(1)
        try:
            final_response = generate_content(client, messages, verbose)
            if final_response:
                print(f"Final response:\n{final_response}")
                break
        except Exception as e:
            print(f"Error generate_content: {e}")
            
def generate_content(client, messages, verbose):
    response = client.models.generate_content(
        model='gemini-2.0-flash-001', 
        contents = messages,
        config = types.GenerateContentConfig(
            tools=[available_functions], system_instruction=system_prompt
            )
    )
    
    if verbose:
        print(f"Prompt tokens: {response.usage_metadata.prompt_token_count}")
        print(f"Response tokens: {response.usage_metadata.candidates_token_count}")
    
    if response.candidates:
        for candidate in response.candidates:
            function_call_content = candidate.content
            messages.append(function_call_content)
                    
    if not response.function_calls:
        return f"Response:\n{response.text}"
    
    func_responses = []
    for function_call_part in response.function_calls:
        func_call_result = call_function(function_call_part, verbose)
        if(not func_call_result.parts or 
           not func_call_result.parts[0].function_response
        ):
            raise Exception("Empty function call result.")
        
        if verbose:
            print(f"-> {func_call_result.parts[0].function_response.response}")
        func_responses.append(func_call_result.parts[0])
        
    if not func_responses:
        raise Exception("No function response was generated, exiting.")
    
    messages.append(types.Content(role="user", parts=func_responses))
    
    
if __name__ == "__main__":
    main()
