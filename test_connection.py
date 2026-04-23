"""
LawDecode AI — Connection Test
Run: python test_connection.py
"""

import os
import httpx
from dotenv import load_dotenv

load_dotenv()

def test_connection():
    print("=" * 50)
    print("  LawDecode AI — Connection Test")
    print("=" * 50)

    # Step 1: Check API Key
    api_key = os.getenv("GROQ_API_KEY")
    if not api_key:
        print("❌ GROQ_API_KEY not found in .env file")
        print("   Create .env with: GROQ_API_KEY=your_key")
        return

    print(f"✅ API Key   : {api_key[:8]}...{api_key[-4:]}")
    print(f"✅ httpx     : {httpx.__version__}")

    # Step 2: Init Groq client
    try:
        from groq import Groq
        import groq
        print(f"✅ groq pkg  : {groq.__version__}")

        http_client = httpx.Client(
            timeout=httpx.Timeout(30.0),
            follow_redirects=True
        )
        client = Groq(api_key=api_key, http_client=http_client)
        print("✅ Client initialized\n")

    except Exception as e:
        print(f"❌ Client init failed: {e}")
        return

    # Step 3: Test all current models
    # ✅ These are the CURRENT supported Groq models (2025)
    models = [
        "llama-3.3-70b-versatile",   # Best quality
        "llama-3.1-8b-instant",      # Fastest
        "mixtral-8x7b-32768",        # Long context
        "gemma2-9b-it",              # Efficient
    ]

    print("Testing models:")
    print("-" * 50)

    working = []
    for model in models:
        try:
            resp = client.chat.completions.create(
                model=model,
                messages=[{"role": "user", "content": "Say OK"}],
                max_tokens=5,
                temperature=0
            )
            reply = resp.choices[0].message.content.strip()
            print(f"  ✅ {model:<35} → '{reply}'")
            working.append(model)

        except Exception as e:
            err = str(e)
            if "decommissioned" in err:
                print(f"  ❌ {model:<35} → DECOMMISSIONED")
            elif "rate_limit" in err.lower():
                print(f"  ⚠️  {model:<35} → Rate limited (key works!)")
                working.append(model)
            else:
                print(f"  ⚠️  {model:<35} → {err[:45]}")

    # Summary
    print("-" * 50)
    if working:
        print(f"\n🎉 {len(working)} model(s) working!")
        print(f"   Best model : {working[0]}")
        print("\n✅ Run: streamlit run app.py")
    else:
        print("\n❌ No models working. Check your API key.")

    print("=" * 50)


if __name__ == "__main__":
    test_connection()