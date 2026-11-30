# 🎓 VMKVEC AI Assistant

An AI-powered, bilingual (English & Tamil) college information chatbot for **Vinayaka Mission's Kirupananda Variyar Engineering College (VMKVEC), Salem**. Built with **Streamlit** and the **Groq LLM API**, it answers questions about fees, faculty, facilities, placements and general college details, using the college's own datasets as its knowledge base. Students can type or speak their questions and hear the answers read aloud.

> Developed for a college hackathon.

---

## ✨ Features

- 🔐 **User authentication**: sign up and log in (SQLite, SHA-256 hashed passwords)
- 🤖 **LLM-powered answers**: Groq API with a selectable model (`llama-3.1-8b-instant`, `llama-3.1-70b-versatile`, `mixtral-8x7b-32768`, `gemma2-9b-it`)
- 📚 **Dataset-grounded responses**: the model is instructed to answer only from the college JSON datasets and to say so when information is missing
- 🛟 **Offline fallback**: if no API key is set or the API fails, keyword matching returns the relevant dataset (fees, faculty, facilities, placements, college info)
- 🌐 **Bilingual UI**: English and Tamil (தமிழ்) interface and responses
- 🎤 **Voice input**: speech-to-text with Google Speech Recognition (`en-IN` / `ta-IN`)
- 🔊 **Voice output**: text-to-speech with gTTS, with an optional auto-play mode
- 💬 **Chat history**: every session is saved as JSON; reload or delete a single chat, or all chats, from the sidebar
- ⚡ **Quick action buttons**: Departments, Fees, Placements, Facilities, HODs, Contact
- 🏫 **College Site button**: shows the campus image, website, contact details and key highlights
- ⚙️ **Settings, API key and profile pages**: choose language, model and voice options, and verify your Groq key

---

## 🧰 Tech Stack

| Layer | Technology |
|---|---|
| Frontend / UI | Streamlit (custom CSS) |
| LLM | Groq API (Llama 3.1, Mixtral, Gemma 2) |
| Speech-to-Text | `SpeechRecognition` + Google Web Speech |
| Text-to-Speech | `gTTS` |
| Auth database | SQLite (`users.db`) |
| Knowledge base | JSON datasets |
| Chat storage | JSON files (one per session) |
| Language | Python 3 |

---

## 🔄 Flowchart

```mermaid
flowchart TD
    A([Start: streamlit run app.py]) --> B[Initialise DB and session state]
    B --> C{Logged in?}
    C -- No --> D[Login / Sign-up page]
    D --> E{Valid credentials?}
    E -- No --> D
    E -- Yes --> F
    C -- Yes --> F[Main chat screen]

    F --> G{Input type}
    G -- Quick action button --> I
    G -- Typed message --> I
    G -- Mic button --> H[Record audio and convert speech to text]
    H --> I[User query]

    I --> J{Groq API key available?}
    J -- Yes --> K[Build system prompt with college datasets]
    K --> L[Send query to Groq LLM]
    L --> M{Response received?}
    M -- Yes --> P[AI answer]
    M -- No --> N
    J -- No --> N[Keyword-based dataset fallback]
    N --> P

    P --> Q[Show answer in chat]
    Q --> R{Auto voice reply on?}
    R -- Yes --> S[gTTS plays audio]
    R -- No --> T
    S --> T[Save chat session as JSON]
    T --> F

    F --> U[Sidebar: New chat / History / College site / Delete / Profile / Settings / API key]
```

---

## 📁 Project Structure

```
VMKVEC-AI-Assistent/
├── app.py                      # Main Streamlit application (auth, UI, AI, voice, chat history)
├── requirements.txt            # Python dependencies
├── users.db                    # SQLite database for user accounts
├── college_images/
│   └── college_logo.jpg        # Campus image shown by the "College Site" button
├── static/
│   └── logo.png                # App logo
└── datasets/                   # Knowledge base
    ├── college_dataset.json    # Overview, history, vision/mission, contact, campus blocks
    ├── facilities_dataset.json # Library, sports, labs, hostel, transport, cafeteria
    ├── faculty_dataset.json    # Faculty count and departments
    ├── fees_dataset.json       # B.Tech, M.Tech and MBA fees
    └── placement_dataset.json  # Overview, recruiters, department-wise placements, training
```

---

## 🚀 Getting Started

### Prerequisites
- Python 3.9 or higher
- A free [Groq API key](https://console.groq.com) (optional; without it the app uses the offline fallback)
- A microphone, for voice input

### Installation

```bash
# 1. Clone the repository
git clone https://github.com/kathir-v-73/VMKVEC-AI-Assistent.git
cd VMKVEC-AI-Assistent

# 2. (Recommended) create a virtual environment
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Run the app
streamlit run app.py
```

> **PyAudio on Windows/Linux:** if installation fails, try `pip install pipwin && pipwin install pyaudio` (Windows) or `sudo apt install portaudio19-dev` first (Linux).

### Usage
1. Open the local URL shown by Streamlit (usually `http://localhost:8501`).
2. **Sign up** for a new account, then **log in**.
3. Open the **API Key** page from the sidebar profile menu, paste your Groq key, choose a model and verify it.
4. Ask a question by typing, tapping a quick action, or pressing 🎤.
5. Switch between English and Tamil, and turn voice replies on or off, in **Settings**.

### Example questions
- *What are the B.Tech fees?*
- *Who are the HODs?*
- *Which companies visit for placements?*
- *What hostel and transport facilities are available?*
- *How can I contact the college?*

---

## 🧠 How It Works

1. All five JSON datasets are merged into one knowledge base.
2. When a query arrives, the app sends it to Groq along with a system prompt that contains the full dataset and tells the model to answer only from it, in the selected language.
3. If the API key is missing or the call fails, `fallback_answer()` matches keywords (`fee`, `faculty`, `lab`, `placement`, `contact`, …) and returns the matching dataset.
4. The conversation is saved to a JSON file so it can be reopened from the sidebar.

---

## 🔒 Security Notes

- Never commit real credentials or API keys to the repository. Enter your Groq key through the app's API Key page.
- Passwords are hashed with SHA-256 without a salt. For production, switch to `bcrypt` or `argon2`.
- `users.db` contains registered users. Add it to `.gitignore` and let the app create it on first run.

---

## 🛣️ Future Improvements

- Salted password hashing (bcrypt) and environment-variable key management
- Retrieval-based search (embeddings) instead of sending the entire dataset in every prompt
- Admin panel to update datasets without editing JSON
- More languages (Hindi, Telugu) and live data from the college website
- Deployment on Streamlit Community Cloud or Hugging Face Spaces

---

## 👨‍💻 Author

**Kathir V**
GitHub: [@kathir-v-73](https://github.com/kathir-v-73)

## 📄 License

This project is for educational purposes. Add a `LICENSE` file (e.g., MIT) if you want others to reuse it.
