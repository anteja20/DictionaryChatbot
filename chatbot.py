import os
import re
import google.generativeai as genai
from dotenv import load_dotenv

from tool import dictionary_tool
from wikipedia_tool import wikipedia_tool

# Load environment variables
load_dotenv()

# Configure Gemini API
genai.configure(api_key=os.getenv("GOOGLE_API_KEY"))

# Load Gemini Models
simple_model = genai.GenerativeModel("gemini-flash-latest")  # Fast and reliable
complex_model = genai.GenerativeModel("gemini-3.5-flash")   # More capable for complex reasoning


def detect_complexity(question):
    """
    Detect if a question is simple or complex based on keywords and structure.
    Returns: "simple" or "complex"
    """
    q_lower = question.lower().strip()
    
    # Simple question indicators
    simple_keywords = [
        "meaning of", "define", "what is", "wiki", "search",
        "spell", "pronunciation", "example", "synonym"
    ]
    
    # Complex question indicators
    complex_keywords = [
        "why", "how", "explain", "compare", "analyze", "difference between",
        "relationship", "impact", "effect", "cause", "solution", "method",
        "process", "theory", "concept", "debate", "argue", "discuss"
    ]
    
    # Check for complex patterns
    complexity_score = 0
    
    # Check if it's a tool-based simple question
    for keyword in simple_keywords:
        if q_lower.startswith(keyword):
            return "simple"
    
    # Count complex keywords
    for keyword in complex_keywords:
        if keyword in q_lower:
            complexity_score += 1
    
    # Check question length (very long questions are often complex)
    if len(q_lower) > 100:
        complexity_score += 1
    
    # Check for multiple clauses/topics
    if q_lower.count(" and ") >= 2:
        complexity_score += 1
    
    if q_lower.count("?") > 1:
        complexity_score += 1
    
    # Decide based on score (lowered threshold from 2 to 1)
    if complexity_score >= 1:
        return "complex"
    else:
        return "simple"


def make_short_answer(text):
    if not text:
        return "Sorry, I could not find a short answer."

    cleaned = re.sub(r"\s+", " ", text).strip()
    cleaned = cleaned.replace(" .", ".").replace(" ,", ",")

    lines = [line.strip() for line in cleaned.split("\n") if line.strip()]
    if len(lines) > 3:
        lines = lines[:3]

    if len(lines) == 1:
        sentences = re.split(r"(?<=[.!?])\s+", cleaned)
        if len(sentences) > 3:
            cleaned = " ".join(sentences[:3])
        else:
            cleaned = " ".join(sentences)
        return cleaned[:300]

    return "\n".join(lines)[:300]


def parse_compound_request(question):
    q = question.lower()
    parsed = {}

    wiki_match = re.search(r"search\s+about\s+(.+?)\s+on\s+wikipedia", q)
    if wiki_match:
        parsed["wiki"] = wiki_match.group(1).strip()
    elif q.startswith("wiki "):
        parsed["wiki"] = q.replace("wiki ", "", 1).strip()

    if q.startswith("meaning of") or q.startswith("tell me the meaning of") or q.startswith("definition of"):
        dict_match = re.search(
            r"(?:meaning of|tell me the meaning of|definition of)\s+(.+?)(?:\s+using\s+a?\s+dictionary|\s+using\s+dictionary|$)",
            q
        )
        if dict_match:
            parsed["dictionary"] = dict_match.group(1).strip()
    elif "using a dictionary" in q or "using dictionary" in q:
        dict_match = re.search(
            r"(.+?)\s+(?:using\s+a?\s+dictionary|using\s+dictionary)",
            q
        )
        if dict_match:
            parsed["dictionary"] = dict_match.group(1).strip()

    return parsed


def safe_generate_content(model, prompt):
    try:
        return model.generate_content(prompt)
    except Exception as e:
        message = str(e)
        if "429" in message or "quota" in message.lower() or "rate limit" in message.lower():
            raise RuntimeError(
                "API quota exceeded. Please check your Google Cloud billing and retry later."
            ) from e
        raise


def ask_bot(question, model_mode="auto"):
    """
    Main chatbot function that returns both response and model used.
    Returns: {"response": "answer", "model": "model-name"}
    """
    q = question.lower().strip()
    model_mode = (model_mode or "auto").lower()

    # ==========================
    # Dictionary Tool
    # ==========================
    if q.startswith("meaning of"):
        word = q.replace("meaning of", "").strip()
        result = dictionary_tool(word)

        if result:
            response = make_short_answer(result)
        else:
            response = "Word not found."

        return {"response": response, "model": "dictionary-tool"}

    # ==========================
    # Wikipedia Tool
    # ==========================
    elif q.startswith("wiki"):
        topic = q.replace("wiki", "").strip()
        response = make_short_answer(wikipedia_tool(topic))
        return {"response": response, "model": "wikipedia-tool"}

    # ==========================
    # Compound Requests (Wiki + Dictionary)
    # ==========================
    parsed = parse_compound_request(question)
    if parsed:
        results = []

        if "wiki" in parsed:
            wiki_response = wikipedia_tool(parsed["wiki"])
            results.append(f"Wikipedia: {make_short_answer(wiki_response)}")

        if "dictionary" in parsed:
            dict_response = dictionary_tool(parsed["dictionary"])
            results.append(f"Dictionary: {make_short_answer(dict_response)}")

        if results:
            return {
                "response": "\n\n".join(results),
                "model": "mixed-tools"
            }

    # ==========================
    # Search Tool (Gemini)
    # ==========================
    elif q.startswith("search"):
        topic = q.replace("search", "").strip()

        prompt = f"""
You are a concise search assistant.

Answer this topic directly:

{topic}

Rules:
- Give the answer in 2 to 3 short lines.
- Use very simple English.
- Do NOT provide website links.
- Do NOT use bullet points.
"""

        selected_model = complex_model if model_mode == "complex" else simple_model
        model_name = "gemini-3.5-flash" if model_mode == "complex" else "gemini-flash-latest"
        response = safe_generate_content(selected_model, prompt)
        return {"response": make_short_answer(response.text), "model": model_name}

    # ==========================
    # General Chat (Model Cascading)
    # ==========================
    else:
        complexity = None
        if model_mode == "auto":
            complexity = detect_complexity(question)
            selected_model = complex_model if complexity == "complex" else simple_model
            model_name = "gemini-3.5-flash" if complexity == "complex" else "gemini-flash-latest"
        elif model_mode == "complex":
            complexity = "complex"
            selected_model = complex_model
            model_name = "gemini-3.5-flash"
        else:
            complexity = "simple"
            selected_model = simple_model
            model_name = "gemini-flash-latest"

        if complexity == "complex":
            prompt = f"""
You are an intelligent assistant. Provide a detailed but concise explanation.

{question}

Rules:
- Be thorough and clear.
- Use simple English when possible.
- Organize your answer logically.
- Limit to 4-5 short lines.
"""
        else:
            prompt = f"""
Answer this in 2 to 3 short lines using very simple English.

{question}
"""

        try:
            response = safe_generate_content(selected_model, prompt)
        except Exception as e:
            if selected_model is complex_model:
                try:
                    response = safe_generate_content(simple_model, prompt)
                    model_name = "gemini-2.5-flash"
                    complexity = "simple"
                except Exception:
                    raise
            else:
                raise

        return {
            "response": make_short_answer(response.text),
            "model": model_name,
            "complexity": complexity
        }
    