# ⚖️ LawDecode AI

### Simplifying Law for Everyone

LawDecode AI is a **GenAI + NLP-powered legal chatbot** designed to make complex legal information simple, accessible, and user-friendly. It can answer legal questions, simplify documents, generate legal formats, and assist users with real-world legal understanding.

---

## 🚀 Features

### 🔍 Ask Legal Questions

* Get clear and structured answers to law-related queries
* Beginner-friendly explanations

---

### 📄 PDF Document Analysis

* Upload legal documents
* Get:

  * Summary
  * Key clauses
  * Obligations & risks
* Simplified into plain English

---

### 🧾 Legal Document Generator

Generate ready-to-use legal templates:

* FIR complaints
* Affidavits
* Rental agreements
* Legal notices

---

### 📚 Legal Term Explainer

* Simple definitions
* Real-world examples
* Usage explanations

---

### 💬 Chat Interface

* Interactive chat like ChatGPT
* Maintains conversation flow
* Clean and user-friendly UI

---

## 🛠️ Tech Stack

* **Frontend:** Streamlit
* **Backend:** Python
* **LLM API:** Groq API
* **PDF Processing:** PyPDF / pdfplumber
* **NLP:** Basic preprocessing + prompt engineering

---

## 📁 Project Structure

```
lawdecode/
│── app.py
│── utils/
│   ├── pdf_reader.py
│   ├── prompts.py
│   ├── llm.py
│── requirements.txt
│── README.md
```

---

## ⚙️ Setup Instructions

### 1️⃣ Clone the Repository

```
git clone https://github.com/your-username/lawdecode.git
cd lawdecode
```

---

### 2️⃣ Create Virtual Environment

```
python -m venv venv
```

Activate:

* Windows:

```
venv\Scripts\activate
```

* Mac/Linux:

```
source venv/bin/activate
```

---

### 3️⃣ Install Dependencies

```
pip install -r requirements.txt
```

---

### 4️⃣ Set Groq API Key

Create a `.env` file and add:

```
GROQ_API_KEY=your_api_key_here
```

---

### 5️⃣ Run the App

```
streamlit run app.py
```

---

## 🧪 Demo Use Cases

Try these in the chatbot:

* *“What happens if a rental agreement is broken?”*
* *“Explain FIR in simple terms”*
* *“Generate FIR for mobile theft”*
* Upload a legal PDF and analyze it

---

## 🎯 Project Goal

✔ Simplify complex legal language
✔ Provide practical legal assistance
✔ Make law accessible to everyone

---

## ⚠️ Disclaimer

This chatbot is for **educational and informational purposes only**.
It does not replace professional legal advice.

---
