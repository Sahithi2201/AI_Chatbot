# 🤖 Nova AI – Intelligent Chatbot

Nova AI is a lightweight AI-powered chatbot built using **Python, Flask, and Google Gemini API**. It provides an interactive conversational experience with user authentication, registration, and persistent chat history.

The application is designed with a clean, user-friendly interface and allows users to create accounts, log in, ask questions, and access their previous conversations.

## ✨ Features

- **AI-Powered Conversations:** Get intelligent responses using Google Gemini API.
- **User Registration:** Create a personal account.
- **Secure Login:** Password hashing and session-based authentication.
- **Chat History:** Save and access previous conversations.
- **Multiple Conversations:** Create and manage separate chats.
- **Interactive Interface:** Clean and responsive chatbot design.
- **Personalized Experience:** Each user can access their own saved chats.

## 🛠️ Technologies Used

| Technology | Purpose |
|---|---|
| Python | Backend programming |
| Flask | Web framework |
| Google Gemini API | AI response generation |
| SQLite | User and chat data storage |
| HTML5 | Webpage structure |
| CSS3 | Styling and layout |
| JavaScript | Frontend interactions |
| Git & GitHub | Version control |

## 📁 Project Structure

```text
AI_Chatbot/
│
├── app.py
├── requirements.txt
├── .env
├── .gitignore
│
└── templates/
    ├── index.html
    ├── login.html
    └── register.html
```

## ⚙️ Installation and Setup

### 1. Clone the Repository

```bash
git clone https://github.com/Sahithi2201/AI_Chatbot.git
```

### 2. Navigate to the Project Folder

```bash
cd AI_Chatbot
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure Environment Variables

Create a `.env` file in the root directory:

```env
GEMINI_API_KEY=your_gemini_api_key
SECRET_KEY=your_secret_key
```

Get your Gemini API key from [Google AI Studio](https://aistudio.google.com/).

**Note:** Never upload your `.env` file or expose your API key publicly.

### 5. Run the Application

```bash
python app.py
```

### 6. Open in Browser

```text
http://127.0.0.1:5000
```

Register an account, log in, and start chatting with Nova AI!

## 🔐 Security

- Passwords are stored using secure password hashing.
- User sessions are managed using Flask sessions.
- API keys are stored in environment variables.
- User conversations are associated with individual accounts.

## 🚀 Future Enhancements

- Deploy the application to a cloud hosting platform.
- Add support for additional AI models.
- Improve chat search and management.
- Add voice-based interaction.
- Introduce dark and light themes.

## 👩‍💻 Developer

**Sahithi Kancharla**


** URL**: https://aichatbot-production-8717fab0.up.railway.app/

- GitHub: [@Sahithi2201](https://github.com/Sahithi2201)
- Project: [Nova AI – AI Chatbot](https://github.com/Sahithi2201/AI_Chatbot)

---

⭐ If you find this project interesting, consider giving the repository a star!

**Built with ❤️ using Python, Flask, and Google Gemini AI.**
