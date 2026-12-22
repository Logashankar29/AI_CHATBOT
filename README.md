# KEC Connect – Student Query Assistant

## Project scope
KEC Connect is a student-developed web prototype with three core parts:
1. Student chatbot interface.
2. FAQ knowledge base containing question-and-answer entries.
3. Private Admin Knowledge Manager for adding, editing, searching and deleting FAQ entries.

The chatbot is the home page. The Knowledge Centre displays stored FAQ entries. Admin Manager requires sign-in.

## Run on Windows
```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python app.py
```
Open `http://127.0.0.1:5000`. Default local admin password: `admin123`.

## Change the admin password
```powershell
$env:KEC_ADMIN_PASSWORD="your-own-password"
$env:KEC_SECRET_KEY="your-long-random-secret"
python app.py
```
Do not deploy this development prototype publicly as-is. Public deployment needs production-grade authentication, secret management, HTTPS, CSRF protection and a production WSGI server.

## Chatbot logic
The app normalizes and tokenizes a student's question, expands common wording using a synonym map, compares the question with FAQ questions/categories/answer keywords, and requires a confidence threshold before returning an answer. Unknown questions receive a fallback instead of an invented college answer. This is rule-based FAQ retrieval, not a generative AI model.

## Admin Knowledge Manager
Admins can sign in, add/edit/search/delete FAQ entries and store an optional reference URL. A URL is stored for traceability only; the application does not independently verify its contents.

## Student interface
Students can ask questions, use suggested questions, clear/end a conversation, and browse FAQ entries in the Knowledge Centre.

## Limitations
Current timetables, live attendance, fees, hostel room allocation, faculty profiles and other changing details may not be available. The chatbot does not connect to live college systems. Verify important information through official KEC channels. This is a student project prototype, not an official KEC service.

## Testing and screenshots
`TEST_REPORT.txt` contains local smoke-test results. Run the app and capture genuine screenshots of the chatbot, a student question, the bot response and the Admin Knowledge Manager.
# AI_CHATBOT
