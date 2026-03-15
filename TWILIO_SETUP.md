# 📞 Twilio Integration - Complete Setup Guide

## Step-by-Step Instructions

### **Step 1: Get Twilio Account**

1. **Sign Up / Login**
   - Go to: https://console.twilio.com
   - Create account or login

2. **Get Your Credentials**
   - **Account SID:** Found on Dashboard (starts with `AC...`)
   - **Auth Token:** Found on Dashboard (click "Show")
   - **Phone Number:** Buy a Twilio number

3. **Copy Credentials**
   ```
   TWILIO_ACCOUNT_SID=ACxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
   TWILIO_AUTH_TOKEN=your_auth_token_here
   TWILIO_PHONE_NUMBER=+1234567890
   ```

---

### **Step 2: Update .env File**

Edit your `.env` file with Twilio credentials:

```bash
notepad .env
```

Add/Update these lines:
```ini
# Twilio Configuration
TWILIO_ACCOUNT_SID=AC-your-actual-account-sid
TWILIO_AUTH_TOKEN=your-actual-auth-token
TWILIO_PHONE_NUMBER=+1234567890
```

**Save and close.**

---

### **Step 3: Install Ngrok**

Ngrok exposes your localhost to the internet so Twilio can send webhooks.

#### Option A: Download Ngrok
1. Go to: https://ngrok.com/download
2. Download for Windows
3. Extract the ZIP file
4. Run: `ngrok.exe http 8000`

#### Option B: Using npm
```bash
npm install -g ngrok
ngrok http 8000
```

#### Option C: Using Chocolatey
```bash
choco install ngrok
ngrok http 8000
```

---

### **Step 4: Run Ngrok**

Open a **NEW terminal/command prompt**:

```bash
cd C:\path\to\ngrok
ngrok http 8000
```

You'll see output like:
```
Forwarding    https://abc123def456.ngrok.io -> http://localhost:8000
```

**Copy the HTTPS URL** (e.g., `https://abc123def456.ngrok.io`)

---

### **Step 5: Configure Twilio Webhook**

1. **Go to Twilio Console**
   - https://console.twilio.com

2. **Navigate to Phone Numbers**
   - Click **Phone Numbers** → **Manage** → **Active Numbers**

3. **Click Your Phone Number**

4. **Configure Voice Webhook**
   - Scroll to **Voice & Fax** section
   - Under **Voice Configuration**:
     - Select **Webhook**
     - Enter: `https://YOUR-NGROK-URL.ngrok.io/api/voice`
     - Select **HTTP POST**
   
5. **Configure Status Callback** (Optional but recommended)
   - Status Callback URL: `https://YOUR-NGROK-URL.ngrok.io/api/voice/status`
   - Enable all status events

6. **Click Save**

---

### **Step 6: Test the Integration**

1. **Make sure everything is running:**
   - ✅ AI Calling Agent: `http://localhost:8000`
   - ✅ Ngrok tunnel: `https://YOUR-URL.ngrok.io`
   - ✅ Twilio webhook configured

2. **Call your Twilio phone number** from any phone

3. **You should hear:**
   > "Hello! Thank you for calling. I'm your AI assistant. How can I help you today?"

4. **Speak naturally** and have a conversation!

---

### **Step 7: Verify Call Logs**

After the call ends:

1. **Check API Analytics:**
   ```bash
   curl http://localhost:8000/api/analytics
   ```

2. **View in Database:**
   ```sql
   SELECT * FROM calls ORDER BY start_time DESC;
   ```

3. **Check API Docs:**
   - Go to: http://localhost:8000/docs
   - Try: `GET /api/call` to see call history

---

## 🔧 Troubleshooting

### Problem: "Webhook not receiving calls"

**Solutions:**
1. Verify ngrok is running: `ngrok http 8000`
2. Check webhook URL uses `https://` not `http://`
3. Ensure URL matches exactly: `https://YOUR-URL.ngrok.io/api/voice`
4. Check firewall settings

### Problem: "404 Not Found"

**Solutions:**
1. Verify app is running: `http://localhost:8000/health`
2. Check endpoint path: `/api/voice` (not `/voice`)
3. Restart the application

### Problem: "API Key Error"

**Solutions:**
1. Check `.env` file has correct Twilio credentials
2. Verify Account SID starts with `AC`
3. Ensure no extra spaces in values
4. Restart app after changing `.env`

### Problem: "No audio/response"

**Solutions:**
1. Check OpenAI API key is valid
2. Check ElevenLabs API key is valid
3. Verify API keys have credits/quota
4. Check application logs for errors

---

## 📊 Monitor Calls

### Real-time Logs
Watch the console where the app is running - you'll see:
```
INFO: Incoming call received
INFO: Processing speech result
INFO: AI response generated
INFO: Call ended
```

### Ngrok Dashboard
- Go to: http://localhost:4040
- See all webhook requests from Twilio
- Inspect request/response details

### Database
```sql
-- View all calls
SELECT id, from_number, status, start_time, duration_seconds, summary
FROM calls
ORDER BY start_time DESC;

-- View conversation messages
SELECT c.from_number, m.role, m.content, m.timestamp
FROM conversation_messages m
JOIN calls c ON m.call_id = c.id
ORDER BY m.timestamp;
```

---

## 🎯 Quick Reference

### Webhook URLs (replace YOUR-URL with ngrok URL)

| Purpose | URL |
|---------|-----|
| **Voice Webhook** | `https://YOUR-URL.ngrok.io/api/voice` |
| **Status Callback** | `https://YOUR-URL.ngrok.io/api/voice/status` |
| **Process Speech** | `https://YOUR-URL.ngrok.io/api/voice/process` |

### API Endpoints (local)

| Endpoint | Purpose |
|----------|---------|
| `GET /health` | Health check |
| `GET /api/analytics` | Call statistics |
| `GET /api/call` | List all calls |
| `GET /api/call/summary?call_id=1` | Get call summary |

---

## ✅ Checklist

Before testing, verify:

- [ ] Twilio account created
- [ ] Phone number purchased
- [ ] Credentials added to `.env`
- [ ] Application running (`http://localhost:8000`)
- [ ] Ngrok running (`https://YOUR-URL.ngrok.io`)
- [ ] Webhook configured in Twilio Console
- [ ] API keys are valid and have credits

---

## 🎉 Success!

When everything works:

1. 📞 Call your Twilio number
2. 🤖 AI answers with greeting
3. 🗣️ Speak your request
4. 🧠 AI processes and responds
5. 📊 Call is logged in database
6. 📈 Analytics available via API

---

**Need help?** Check the application logs or visit http://localhost:8000/docs
