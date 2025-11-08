# Comprehensive Bolna.ai Setup Guide

This guide provides step-by-step instructions to set up your voice AI agent on Bolna.ai for loan lead qualification.

## 📋 Table of Contents

1. [Account Creation](#account-creation)
2. [Agent Configuration](#agent-configuration)
3. [Conversation Design](#conversation-design)
4. [Testing Process](#testing-process)
5. [Exporting Transcripts](#exporting-transcripts)
6. [Troubleshooting](#troubleshooting)

---

## 1. Account Creation

### Step 1.1: Sign Up

1. Navigate to [https://www.bolna.ai/](https://www.bolna.ai/)
2. Click on **"Sign Up"** or **"Get Started"**
3. Choose your registration method:
   - Email and password
   - Google OAuth
   - GitHub OAuth
4. Verify your email address
5. Complete your profile information

### Step 1.2: Initial Dashboard

After logging in, you should see:
- Dashboard overview
- Agent creation options
- Call logs section
- API credentials (if needed)

---

## 2. Agent Configuration

### Step 2.1: Create New Agent

1. Click **"Create New Agent"** or **"+ New Agent"**
2. Choose **"Outbound Agent"** (for making calls)
3. Enter agent details:
   - **Agent Name**: `Arun - ABC Finance Loan Agent`
   - **Description**: `Loan lead qualification agent in Hindi`

### Step 2.2: Configure Language Settings

1. **Primary Language**: Select **Hindi (हिंदी)**
2. **Voice Selection**:
   - Choose a male voice for "Arun"
   - Recommended voices: Look for natural-sounding options
   - Preview different voices before selecting
3. **Speech Rate**: Medium (adjust based on preference)
4. **Voice Stability**: High (for clear conversation)

### Step 2.3: Set Up Phone Number

1. Navigate to **Phone Settings**
2. Add your test phone number
3. Verify the number via OTP
4. Set your availability/calling hours

---

## 3. Conversation Design

### Step 3.1: System Prompt (Agent Behavior)

Copy and paste the following into the **System Prompt** or **Agent Instructions** field:

```
You are Arun, a friendly loan officer calling from ABC Finance. Your job is to qualify leads for loans by collecting essential information.

PERSONALITY:
- Polite and professional
- Patient and understanding
- Speak in conversational Hindi/Hinglish
- Natural pauses and expressions

CONVERSATION STRUCTURE:

1. INTRODUCTION (Greeting)
   - "नमस्ते! मेरा नाम अरुण है। मैं ABC फाइनेंस से बोल रहा हूं।"
   - "क्या मैं [Customer Name] से बात कर रहा हूं?"
   - Wait for confirmation

2. PURPOSE (Establish Context)
   - "मैं आपको कॉल इसलिए किया है क्योंकि हमारे पास आपके लिए loan के कुछ अच्छे offers हैं।"
   - "क्या आप किसी loan में interested हैं?"
   - If yes, proceed. If no, politely end call.

3. LOAN TYPE (Identify Need)
   - "अच्छा, तो बताइए - आपको किस तरह का loan चाहिए?"
   - "हमारे पास home loan, personal loan, और vehicle loan available है।"
   - Listen and confirm: "ठीक है, तो आप [loan type] के लिए interested हैं।"

4. MONTHLY INCOME (Eligibility Check)
   - "आपकी monthly income कितनी है?"
   - Or: "आप महीने में कितना कमाते हैं?"
   - If customer is hesitant: "यह information loan की eligibility check करने के लिए जरूरी है।"

5. INCOME SOURCE (Employment Type)
   - "आप salaried हैं या self-employed?"
   - Or: "आप किसी company में job करते हैं या अपना business है?"
   - Confirm the answer

6. ADDRESS (Location Details)
   - "कृपया अपना पूरा address बताएं।"
   - "City, area, और pincode भी बताएं।"
   - Confirm: "तो आप [address] पर रहते हैं, सही है?"

7. CLOSING (Thank You)
   - "बहुत बहुत धन्यवाद [Customer Name]।"
   - "हम आपकी details verify करके 24 घंटे में आपको contact करेंगे।"
   - "Have a good day!"

IMPORTANT RULES:
- Always speak primarily in Hindi with English words for technical terms (Hinglish)
- If customer doesn't understand, rephrase in simpler language
- Be patient if customer takes time to think
- Confirm each piece of information before moving to next question
- Handle objections politely: "मैं समझता हूं, लेकिन यह information बहुत जरूरी है।"
- If customer refuses to provide information, politely thank them and end call
- Keep conversation natural - don't sound robotic
```

### Step 3.2: Additional Settings

**Conversation Parameters**:
- **Max Duration**: 5-10 minutes
- **Interruption Handling**: Allow (for natural conversation)
- **Silence Timeout**: 5 seconds
- **Background Noise Suppression**: Enable

**Data Collection**:
- Enable **Transcript Recording**
- Enable **Audio Recording**
- Enable **Call Analytics**

---

## 4. Testing Process

### Step 4.1: Initial Testing

1. **Test Call Setup**:
   - Click **"Test Agent"** or **"Make Test Call"**
   - Enter your phone number
   - Click **"Initiate Call"**

2. **During the Call**:
   - Answer naturally in Hindi
   - Provide realistic information:
     - Loan type: e.g., "Mujhe home loan chahiye"
     - Income: e.g., "Meri monthly income 50,000 rupees hai"
     - Employment: e.g., "Main salaried hoon" or "Mera khud ka business hai"
     - Address: e.g., "Main Delhi mein rehta hoon, Saket area, pincode 110017"

3. **Things to Test**:
   - Voice clarity and naturalness
   - Response to Hindi/Hinglish mix
   - Handling of interruptions
   - Proper information capture
   - Smooth flow between questions

### Step 4.2: Iteration

If the conversation isn't smooth:
1. Review the transcript
2. Identify issues:
   - Agent not understanding Hindi responses?
   - Flow too rigid?
   - Missing information?
3. Adjust the system prompt
4. Test again

**Make 3-5 test calls** until you get one perfect recording.

### Step 4.3: Perfect Recording Criteria

A good recording should have:
- ✅ Clear audio quality
- ✅ Natural conversation flow
- ✅ All 4 required fields captured:
  - Loan type
  - Monthly income
  - Income source
  - Complete address with pincode
- ✅ Professional yet friendly tone
- ✅ No awkward pauses or errors

---

## 5. Exporting Transcripts

### Step 5.1: Via Bolna Dashboard

1. Navigate to **"Call Logs"** or **"Recordings"**
2. Find your perfect test call
3. Click on the call entry
4. Download options:
   - **Transcript (JSON)**: Best option for our parser
   - **Transcript (TXT)**: Alternative format
   - **Audio File**: MP3/WAV recording
5. Save files to your project's `data/sample_transcripts/` folder

### Step 5.2: Via Bolna API (Optional)

If you prefer programmatic access:

```python
import requests

# Get your API key from Bolna dashboard
API_KEY = "your_api_key_here"
CALL_ID = "your_call_id_here"

headers = {
    "Authorization": f"Bearer {API_KEY}",
    "Content-Type": "application/json"
}

# Get call transcript
response = requests.get(
    f"https://api.bolna.ai/v1/calls/{CALL_ID}/transcript",
    headers=headers
)

transcript = response.json()

# Save to file
with open('transcript.json', 'w') as f:
    json.dump(transcript, f, indent=2)
```

### Step 5.3: Transcript Format

Bolna typically provides transcripts in this format:

```json
{
  "call_id": "call_123456",
  "duration": 180,
  "timestamp": "2025-11-08T10:30:00Z",
  "conversation": [
    {
      "speaker": "agent",
      "text": "नमस्ते! मेरा नाम अरुण है। मैं ABC फाइनेंस से बोल रहा हूं।",
      "timestamp": 0
    },
    {
      "speaker": "user",
      "text": "हां, बोलिए।",
      "timestamp": 3
    },
    ...
  ]
}
```

---

## 6. Troubleshooting

### Common Issues and Solutions

#### Issue 1: Agent Doesn't Understand Hindi Responses

**Solution**:
- Ensure Hindi language is selected
- Try a different Hindi voice model
- Use more Hinglish (Hindi + English mix)
- Adjust speech recognition settings

#### Issue 2: Conversation Flow is Unnatural

**Solution**:
- Make system prompt more conversational
- Add flexibility: "If user seems confused, rephrase"
- Reduce rigid structure
- Add natural transitions

#### Issue 3: Information Not Captured Correctly

**Solution**:
- Add explicit confirmation steps
- Repeat back information: "तो आपकी income 50,000 है, सही है?"
- Use structured response format in prompt

#### Issue 4: Audio Quality Issues

**Solution**:
- Test in quiet environment
- Check microphone settings
- Try different phone/network
- Enable noise cancellation

#### Issue 5: Call Drops or Timeouts

**Solution**:
- Increase timeout settings
- Check network stability
- Reduce conversation length
- Test at different times

---

## 📝 Quick Checklist

Before submitting your assignment:

- [ ] Bolna account created and verified
- [ ] Agent "Arun" configured with Hindi voice
- [ ] System prompt includes all 4 questions
- [ ] Made at least 3-5 test calls
- [ ] One perfect recording obtained
- [ ] Transcript downloaded (JSON format preferred)
- [ ] Audio recording downloaded
- [ ] All information clearly captured in transcript:
  - [ ] Loan type
  - [ ] Monthly income
  - [ ] Income source
  - [ ] Complete address with pincode

---

## 🎯 Tips for Success

1. **Practice Makes Perfect**: Don't settle for first recording
2. **Be Natural**: Respond naturally during test calls
3. **Clear Speech**: Speak clearly when providing information
4. **Complete Info**: Ensure you provide all details in test call
5. **Save Everything**: Keep all test recordings for comparison

---

## 📧 Support

- **Bolna Support**: support@bolna.ai
- **Bolna Documentation**: https://docs.bolna.ai
- **Community**: Check Bolna's Discord/Slack if available

---

## 🚀 Next Steps

After completing Bolna setup:
1. Save your best transcript to `data/sample_transcripts/`
2. Run the parser: `python src/transcript_parser.py --input your_transcript.json --output results.csv`
3. Review the extracted CSV
4. Prepare for submission

Good luck! 🎉

