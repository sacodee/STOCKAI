import os
import requests
import json
import csv
import hashlib
import re
import google.generativeai as genai
import time
from Prompts.suggestions import STOCK_ANALYSIS_PROMPT

GEMINI_MODEL = 'gemini-2.5-flash'
PERPLEXITY_API_URL = "https://api.perplexity.ai/chat/completions"
PERPLEXITY_MODEL = "sonar"  # or "sonar-pro", "sonar-reasoning"


try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    raise ImportError(
        "Could not import python-dotenv. Please install it with 'pip install python-dotenv'."
    )

def configure_gemini():
    """Configure the Gemini API with environment variables"""
    api_key = os.environ.get('GEMINI_API_KEY')
    if not api_key:
        raise ValueError("GEMINI_API_KEY environment variable not set")
    
    genai.configure(api_key=api_key)
    return genai.GenerativeModel(GEMINI_MODEL)

def configure_perplexity():
    """Configure the Perplexity API with environment variables"""
    api_key = os.environ.get('PERPLEX_KEY')
    if not api_key:
        raise ValueError("PERPLEX_KEY environment variable not set")
    return api_key


def create_prompt(stock_symbol='AAPL', duration='1-year'):
    """Create the formatted prompt with variables"""
    variables = {
        'stock_symbol': stock_symbol,
        'duration': duration
    }
    
    try:
        final_prompt = STOCK_ANALYSIS_PROMPT.format(**variables)
        return final_prompt
    except KeyError as e:
        raise ValueError(f"Missing variable in prompt template: {e}")
    except Exception as e:
        raise ValueError(f"Error formatting prompt: {e}")

def gemini_call(prompt, model, max_retries=3, retry_delay=2):
    """Make API call to Gemini with retry logic"""
    for attempt in range(max_retries):
        try:
            response = model.generate_content(prompt)
            return response.text
            
        except Exception as e:
            if attempt == max_retries - 1:
                raise e
            print(f"Attempt {attempt + 1} failed. Retrying in {retry_delay} seconds...")
            time.sleep(retry_delay)
            retry_delay *= 2  # Exponential backoff



def perplexity_call(prompt, api_key, model=PERPLEXITY_MODEL, max_retries=3, retry_delay=2):
    """Make API call to Perplexity with retry logic"""
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json"
    }
    
    payload = {
        "model": model,
        "messages": [
            {
                "role": "system",
                "content": "You are a financial analyst specializing in stock market analysis and investment recommendations."
            },
            {
                "role": "user",
                "content": prompt
            }
        ],
        "temperature": 0.1,
        "max_tokens": 2000
    }
    
    for attempt in range(max_retries):
        try:
            response = requests.post(PERPLEXITY_API_URL, headers=headers, json=payload)
            response.raise_for_status()
            
            result = response.json()
            return result['choices'][0]['message']['content']
            
        except requests.exceptions.RequestException as e:
            if attempt == max_retries - 1:
                raise e
            print(f"Attempt {attempt + 1} failed. Retrying in {retry_delay} seconds...")
            time.sleep(retry_delay)
            retry_delay *= 2  # Exponential backoff
        except (KeyError, IndexError) as e:
            raise ValueError(f"Unexpected response format from Perplexity API: {e}")



def main():
    """Main function to execute the Gemini call"""
    try:
       
        print("Choose API to use:")
        print("1. Gemini")
        print("2. Perplexity")
        choice = input("Enter choice (1 or 2): ").strip()
        
        stock_symbol = input("Enter stock symbol (default: AAPL): ").strip() or 'AAPL'
        duration = input("Enter duration (default: 1-year): ").strip() or '1-year'

        prompt = create_prompt(stock_symbol= stock_symbol, duration= duration)
        print("=== PROMPT BEING SENT ===")
        print(prompt)
        print("=========================\n")
        
        if choice == '1':
            # Gemini call (using your existing gemini functions)
       
            # Configure Gemini
            print("Configuring Gemini API...")
            model = configure_gemini()
        
        
            # Make API call
            print("Calling Gemini API...")
            response_text = gemini_call(prompt, model)
        
            # Print the response
            print("=== GEMINI RESPONSE ===")
            print(response_text)
        
        elif choice == '2':
            # Perplexity call
            papi_key=configure_perplexity()

            response_text = perplexity_call(prompt,papi_key, PERPLEXITY_MODEL)
             # Print the response
            print("=== PERPLEXITY RESPONSE ===")
            print(response_text)
        
        return response_text
        
    except ValueError as e:
        print(f"Configuration error: {e}")
        return None
    except Exception as e:
        print(f"Unexpected error: {e}")
        return None


if __name__ == "__main__":
    # Run the main function when script is executed directly
    main()
    
    # Example of using the convenience function
  
  