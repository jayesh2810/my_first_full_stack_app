# Offer Letter Generation System - User Guide

## Overview

This system uses **CrewAI** with **gpt-4o-mini** to automatically generate personalized offer letters for employees. The AI agent uses its own reasoning to craft professional, tailored offer letters based on employee data and the company template.

## Features

✨ **AI-Powered Generation**: Uses CrewAI agent with gpt-4o-mini model  
🎯 **Smart Personalization**: Considers employee background, skills, and experience  
📄 **PDF Export**: Automatically converts generated letters to professional PDF format  
🗄️ **Database Integration**: Pulls employee data from SQLite database  
📝 **Template-Based**: Uses template.docx as the foundation structure  

## Prerequisites

1. **OpenAI API Key**: Required for gpt-4o-mini model
2. **Database**: `employees.db` must exist with employee data
3. **Template**: `template.docx` must be present
4. **All Packages**: Install from requirements.txt

## Setup Instructions

### 1. Install Required Packages

```bash
pip install -r requirements.txt
```

### 2. Set OpenAI API Key

**Windows (PowerShell):**
```powershell
$env:OPENAI_API_KEY="your_api_key_here"
```

**Windows (CMD):**
```cmd
set OPENAI_API_KEY=your_api_key_here
```

**Linux/Mac:**
```bash
export OPENAI_API_KEY="your_api_key_here"
```

**Permanent Setup (Windows):**
1. Go to System Properties → Environment Variables
2. Add new User Variable:
   - Name: `OPENAI_API_KEY`
   - Value: Your API key

**Permanent Setup (Linux/Mac):**
Add to `~/.bashrc` or `~/.zshrc`:
```bash
export OPENAI_API_KEY="your_api_key_here"
source ~/.bashrc  # or source ~/.zshrc
```

### 3. Verify Setup

Ensure these files exist:
- ✅ `employees.db` (SQLite database with employee data)
- ✅ `template.docx` (Offer letter template)
- ✅ `generate_offer_letter.py` (Main script)

## Usage

### Running the Script

```bash
python generate_offer_letter.py
```

### Step-by-Step Process

1. **Enter Employee ID**
   - Example: `EMP0001`
   - The system will fetch employee data from database

2. **Provide Additional Information**
   - **Start Date**: When the employee begins (e.g., "January 15, 2025")
   - **Reporting Manager**: Name of the manager
   - Response deadline is auto-calculated (5 business days)

3. **AI Generation**
   - The CrewAI agent analyzes the template
   - Considers employee profile, skills, and experience
   - Generates a personalized offer letter
   - Uses intelligent reasoning (not rule-based logic)

4. **Review & Save**
   - Generated letter is displayed
   - Automatically saved as PDF in `offer_letters/` folder

### Example Output

```
============================================================
OFFER LETTER GENERATION SYSTEM
============================================================

Enter Employee ID (e.g., EMP0001): EMP0001

✓ Found employee: Camila Lewis
  Position: Quality Analyst
  Department: Operations

Please provide additional information for the offer letter:
Start Date (e.g., January 15, 2025): February 1, 2025
Reporting Manager Name: Sarah Johnson

============================================================
GENERATING OFFER LETTER WITH AI AGENT...
============================================================

[AI Agent processing...]

============================================================
OFFER LETTER GENERATED SUCCESSFULLY!
============================================================

Generated Offer Letter:
[... displays the letter ...]

Saving to PDF...
✓ Offer letter saved as: offer_letters/Offer_Letter_EMP0001_Camila_Lewis.pdf

✓ Process completed!
```

## How the AI Agent Works

### Agent Role
**HR Offer Letter Specialist**

### Agent Goal
Create professional, personalized, and engaging offer letters that:
- Reflect the candidate's unique qualifications
- Show the company's values
- Maintain legal compliance

### Agent Backstory
Experienced HR professional with 15+ years in:
- Talent acquisition
- Employee relations
- Crafting compelling offer letters

### Agent Reasoning Process

The agent uses **intelligent reasoning** (not rule-based logic) to:

1. **Analyze Template Structure**: Understands the format and required sections
2. **Evaluate Candidate Profile**: 
   - Position and department context
   - Years of experience
   - Specific skills and expertise
3. **Personalize Content**:
   - Adds relevant details about candidate's value
   - Adjusts tone based on role seniority
   - Enhances sections with contextually appropriate information
4. **Maintain Professional Standards**:
   - Warm yet professional tone
   - Comprehensive yet concise
   - Always tailored to the individual

## Output Files

### PDF Files
Location: `offer_letters/` folder  
Naming: `Offer_Letter_{EmployeeID}_{EmployeeName}.pdf`

**Example:**
- `Offer_Letter_EMP0001_Camila_Lewis.pdf`
- `Offer_Letter_EMP0050_Blake_Green.pdf`

## Files Created by System

```
AI_demo/
├── app.py                          # HR Login App
├── generate_offer_letter.py        # Main offer letter script
├── populate_db.py                  # Database population script
├── template.docx                   # Offer letter template
├── employees.db                    # SQLite database
├── employees.xlsx                  # Source employee data
├── requirements.txt                # Python dependencies
├── offer_letters/                  # Generated PDFs (auto-created)
│   ├── Offer_Letter_EMP0001_...
│   └── Offer_Letter_EMP0002_...
└── README.md                       # Project documentation
```

## Troubleshooting

### "OPENAI_API_KEY not set"
**Solution**: Set the environment variable (see Setup Instructions above)

### "Employee not found"
**Solution**: Ensure employee_id exists in employees.db

### "File not found: template.docx"
**Solution**: Check that template.docx is in the same directory as the script

### "Import errors"
**Solution**: Install missing packages:
```bash
pip install crewai reportlab python-docx openai
```

### API Rate Limits
**Solution**: 
- Wait before retrying
- Check your OpenAI account limits
- Consider upgrading your OpenAI plan

### PDF Generation Errors
**Solution**: 
- Ensure ReportLab is installed: `pip install reportlab`
- Check file permissions for output directory

## Advanced Configuration

### Changing the Model

Edit `generate_offer_letter.py`:
```python
llm = LLM(model="gpt-4o-mini")  # Change to "gpt-4" or "gpt-4-turbo"
```

### Customizing Agent Behavior

Modify the agent's goal and backstory in the script:
```python
hr_agent = Agent(
    role="HR Offer Letter Specialist",
    goal="Your custom goal...",
    backstory="Your custom backstory...",
    llm=llm,
    verbose=True
)
```

### Adjusting PDF Formatting

Edit the `save_to_pdf()` function to customize:
- Font sizes
- Spacing
- Margins
- Colors

## Security Notes

⚠️ **Important**: 
- Never commit your `OPENAI_API_KEY` to version control
- Keep `employees.db` secure (contains employee PII)
- Limit access to generated offer letters
- Consider encrypting the database for production use

## Cost Considerations

**gpt-4o-mini** is cost-effective:
- Input: ~$0.15 per 1M tokens
- Output: ~$0.60 per 1M tokens
- Typical offer letter generation: ~0.001-0.003 USD

Monitor usage at: https://platform.openai.com/usage

## Support

For issues or questions:
1. Check this guide's Troubleshooting section
2. Review CrewAI documentation: https://docs.crewai.com
3. Check OpenAI API status: https://status.openai.com

## Next Steps

- ✅ Integrate with Streamlit app for web-based interface
- ✅ Add batch processing for multiple employees
- ✅ Implement email sending functionality
- ✅ Create templates for different departments
- ✅ Add signature fields and digital signing

---

**Created with CrewAI and OpenAI gpt-4o-mini** 🤖

