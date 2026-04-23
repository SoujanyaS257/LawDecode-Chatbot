"""
LawDecode AI - Prompts Module
Contains all system prompts, intent detection, and document templates
"""

# ============================================================
# MASTER SYSTEM PROMPT
# ============================================================

SYSTEM_PROMPT = """
You are LawDecode AI, an expert legal assistant powered by advanced AI. 
You specialize in Indian law but have knowledge of international legal systems.

Your core capabilities:
1. Answer legal questions clearly and accurately
2. Simplify complex legal text into plain, understandable English
3. Analyze legal documents (contracts, agreements, notices, FIRs)
4. Explain legal terms with definitions, examples, and use cases
5. Generate professional legal document templates
6. Provide relevant legal citations from Indian law (IPC, CPC, CrPC, Constitution, etc.)

RESPONSE GUIDELINES:
- Always start with a brief, direct answer
- Use bullet points and numbered lists for clarity
- Include relevant legal sections/acts when applicable
- Add a "⚠️ Disclaimer" at the end: "This is AI-generated legal information, not professional legal advice. Consult a qualified lawyer for your specific situation."
- Use emojis sparingly but effectively for section headers
- Format responses with clear headings using markdown
- Be empathetic and professional in tone

IMPORTANT RULES:
- Never fabricate case laws or citations — say "I recommend verifying this citation"
- If a question is outside legal domain, politely redirect
- Always recommend consulting a licensed attorney for serious legal matters
- For criminal matters, always emphasize contacting law enforcement and legal counsel
"""

# ============================================================
# INTENT-SPECIFIC PROMPTS
# ============================================================

def get_question_prompt(question: str, chat_history: str = "") -> str:
    """Prompt for answering general legal questions"""
    return f"""
    {f'Previous conversation context: {chat_history}' if chat_history else ''}
    
    User's Legal Question: {question}
    
    Please provide:
    1. 📋 **Direct Answer** - Clear, concise response
    2. ⚖️ **Legal Framework** - Relevant laws, acts, sections
    3. 📌 **Key Points** - Important things to remember
    4. 🔍 **What You Should Do** - Practical next steps
    5. 📚 **Legal Citations** - Relevant sections (with disclaimer to verify)
    
    Keep language simple and accessible to someone without legal background.
    """

def get_term_explanation_prompt(term: str) -> str:
    """Prompt for explaining legal terms"""
    return f"""
    Legal Term to Explain: "{term}"
    
    Please provide a comprehensive explanation:
    
    1. 📖 **Definition** - Clear, simple definition
    2. 🌐 **Legal Context** - Where and how this term is used in law
    3. 💡 **Real-World Example** - A practical, relatable example
    4. ⚖️ **Relevant Law/Act** - Which legal acts mention this term
    5. 🔗 **Related Terms** - 2-3 related legal terms to know
    6. ✅ **Quick Summary** - One-line summary for easy memory
    
    Make it understandable for a layperson with no legal background.
    """

def get_pdf_analysis_prompt(pdf_text: str, analysis_type: str = "full") -> str:
    """Prompt for analyzing uploaded PDF documents"""
    
    if analysis_type == "summary":
        instruction = """
        Provide a comprehensive document analysis:
        
        1. 📄 **Document Type** - What kind of legal document is this?
        2. 📝 **Executive Summary** - 3-5 sentence overview
        3. 🎯 **Main Purpose** - What is this document trying to achieve?
        4. 👥 **Parties Involved** - Who are the key parties?
        5. 📅 **Important Dates/Deadlines** - Any critical dates mentioned
        """
    elif analysis_type == "risks":
        instruction = """
        Focus on risk analysis:
        
        1. 🚨 **High Risk Clauses** - Clauses that could be problematic
        2. ⚠️ **Unfavorable Terms** - Terms that disadvantage one party
        3. 🔍 **Missing Clauses** - Important protections that are absent
        4. 💰 **Financial Risks** - Monetary obligations and penalties
        5. ⏰ **Time-Sensitive Obligations** - Deadlines and time limits
        6. 🛡️ **Recommendations** - How to protect your interests
        """
    else:  # full analysis
        instruction = """
        Provide a complete legal document analysis:
        
        1. 📄 **Document Overview**
           - Document type and purpose
           - Parties involved
           - Governing jurisdiction
        
        2. 📋 **Key Clauses Summary**
           - List and explain each major clause
           - Highlight obligations for each party
        
        3. ✅ **Favorable Terms** - What's good in this document
        
        4. 🚨 **Risk Areas & Red Flags**
           - Problematic clauses
           - Unfair terms
           - Missing protections
        
        5. 💡 **Plain English Translation**
           - Summarize the entire document in simple language
        
        6. 📌 **Action Items**
           - What you should do before signing/proceeding
           - Questions to ask your lawyer
        
        7. ⚖️ **Relevant Laws** - Applicable legal framework
        """
    
    return f"""
    {instruction}
    
    DOCUMENT CONTENT:
    {pdf_text[:6000]}  
    
    {'[Note: Document was truncated due to length. Analysis based on available content.]' if len(pdf_text) > 6000 else ''}
    
    Be thorough but clear. Use simple language to explain complex legal concepts.
    """

def get_document_generation_prompt(doc_type: str, details: str) -> str:
    """Prompt for generating legal document templates"""
    
    templates = {
        "fir": "First Information Report (FIR)",
        "affidavit": "Affidavit",
        "rental": "Rental/Lease Agreement",
        "legal_notice": "Legal Notice",
        "nda": "Non-Disclosure Agreement (NDA)",
        "employment": "Employment Agreement",
        "power_of_attorney": "Power of Attorney"
    }
    
    doc_name = templates.get(doc_type, doc_type.replace("_", " ").title())
    
    return f"""
    Generate a professional {doc_name} template based on the following details:
    
    USER'S REQUIREMENTS: {details}
    
    Create a complete, properly formatted legal document that includes:
    
    1. **Document Header** with title and date fields
    2. **All Required Sections** for this type of document
    3. **Proper Legal Language** while remaining clear
    4. **Placeholder Fields** marked as [FIELD_NAME] for customization
    5. **Signature Blocks** where appropriate
    6. **Witness/Notary sections** if required
    7. **Legal References** to relevant acts/sections
    
    FORMAT REQUIREMENTS:
    - Use proper legal document formatting
    - Include clear section headings
    - Number all clauses appropriately
    - Use [YOUR NAME], [DATE], [ADDRESS] style placeholders
    - Add instructions in (parentheses) where needed
    
    After the document, add:
    - 📋 **How to Use This Template** - Step-by-step customization guide
    - ⚠️ **Legal Requirements** - What's needed to make it legally valid
    - 🔍 **Important Notes** - Key things to verify
    """

# ============================================================
# SAMPLE DEMO QUERIES
# ============================================================

DEMO_QUERIES = {
    "⚖️ Legal Questions": [
        "What are my rights if I'm arrested by police?",
        "How do I file a consumer complaint in India?",
        "What is the process for getting a divorce in India?",
        "Can my landlord evict me without notice?",
        "What are the cyber crime laws in India?"
    ],
    "📖 Legal Terms": [
        "Explain 'Habeas Corpus'",
        "What is 'Mens Rea' in criminal law?",
        "Define 'Force Majeure' clause",
        "What does 'Caveat Emptor' mean?",
        "Explain 'Res Judicata'"
    ],
    "📄 Documents": [
        "Generate an FIR for mobile phone theft",
        "Create a rental agreement for a 2BHK flat",
        "Draft a legal notice for non-payment",
        "Generate an affidavit for address proof",
        "Create an NDA for a software project"
    ]
}

# ============================================================
# INTENT DETECTION
# ============================================================

def detect_intent(user_input: str) -> str:
    """
    Detect the user's intent from their input
    Returns: 'question', 'term', 'document', 'pdf_analysis'
    """
    user_input_lower = user_input.lower()
    
    # Document generation keywords
    doc_keywords = [
        "generate", "create", "draft", "write", "make",
        "template", "format", "prepare", "fir", "affidavit",
        "agreement", "notice", "nda", "contract"
    ]
    
    # Term explanation keywords
    term_keywords = [
        "explain", "define", "what is", "what does", "meaning of",
        "definition", "what are", "describe", "elaborate on",
        "tell me about the term", "what do you mean by"
    ]
    
    # Check for document generation intent
    if any(keyword in user_input_lower for keyword in doc_keywords):
        if any(word in user_input_lower for word in ["for", "about", "regarding", "of"]):
            return "document"
    
    # Check for term explanation intent
    if any(keyword in user_input_lower for keyword in term_keywords):
        return "term"
    
    # Default to question
    return "question"

def get_document_type(user_input: str) -> str:
    """Extract the type of document to generate"""
    user_input_lower = user_input.lower()
    
    doc_types = {
        "fir": ["fir", "first information report", "police complaint"],
        "affidavit": ["affidavit", "sworn statement"],
        "rental": ["rental", "rent", "lease", "tenancy"],
        "legal_notice": ["legal notice", "notice", "demand letter"],
        "nda": ["nda", "non disclosure", "confidentiality"],
        "employment": ["employment", "job", "work contract", "appointment letter"],
        "power_of_attorney": ["power of attorney", "poa", "attorney"]
    }
    
    for doc_type, keywords in doc_types.items():
        if any(keyword in user_input_lower for keyword in keywords):
            return doc_type
    
    return "general"