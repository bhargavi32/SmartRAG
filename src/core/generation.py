from typing import List, Dict, Any
from .settings import settings
import openai
from openai import OpenAI

def generate_answer(query: str, contexts: List[Dict[str, Any]]) -> Dict[str, Any]:
    """
    Generate a comprehensive answer from retrieved contexts using LLM.
    Falls back to best context if no OpenAI API key is provided.
    """
    
    # If no OpenAI API key, return the best context as-is
    if not settings.OPENAI_API_KEY:
        if not contexts:
            return {
                "answer": "No relevant information found.",
                "method": "fallback",
                "sources": []
            }
        
        best_context = contexts[0]  # Highest scoring context
        return {
            "answer": best_context.get("document", "No content available."),
            "method": "best_context",
            "sources": [best_context.get("metadata", {}).get("source", "Unknown")],
            "score": best_context.get("score", 0.0)
        }
    
    # If we have OpenAI API key, use LLM to synthesize answer
    try:
        client = OpenAI(api_key=settings.OPENAI_API_KEY)
        
        # Prepare context text from all retrieved chunks
        context_text = "\n\n".join([
            f"Context {i+1}: {ctx['document']}"
            for i, ctx in enumerate(contexts[:5])  # Use top 5 contexts
        ])
        
        # Create prompt for LLM
        prompt = f"""Based on the following context information, provide a comprehensive and accurate answer to the user's question.

Question: {query}

Context Information:
{context_text}

Instructions:
- Provide a clear, concise, and comprehensive answer
- Only use information from the provided context
- If the context doesn't contain enough information, say so
- Be specific and cite relevant details from the context

Answer:"""

        response = client.chat.completions.create(
            model=settings.LLM_MODEL,
            messages=[
                {"role": "system", "content": "You are a helpful AI assistant that answers questions based on provided context. Only use the information given in the context."},
                {"role": "user", "content": prompt}
            ],
            max_tokens=500,
            temperature=0.1
        )
        
        answer = response.choices[0].message.content.strip()
        sources = list(set([ctx.get("metadata", {}).get("source", "Unknown") for ctx in contexts]))
        
        return {
            "answer": answer,
            "method": "llm_synthesis",
            "sources": sources,
            "num_contexts_used": len(contexts)
        }
        
    except Exception as e:
        # Fallback to best context if LLM fails
        print(f"LLM generation failed: {str(e)}")
        if contexts:
            best_context = contexts[0]
            return {
                "answer": best_context.get("document", "No content available."),
                "method": "fallback_after_error",
                "sources": [best_context.get("metadata", {}).get("source", "Unknown")],
                "error": str(e)
            }
        else:
            return {
                "answer": "No relevant information found and LLM generation failed.",
                "method": "error",
                "error": str(e)
            }
