"""LLM-based CV data extraction with system prompt"""
from transformers import pipeline
import json
import re
from typing import Dict, Any, Optional
import os


class LLMExtractor:
    def __init__(self, model_name: str = "Qwen/Qwen3-0.6B"):
        self.pipe = pipeline("text-generation", model=model_name)
        self.system_prompt = self._get_system_prompt()
    
    def _get_system_prompt(self) -> str:
        """System prompt for CV data extraction"""
        return """You are a professional CV data extraction assistant. Extract information from CV text and return ONLY valid JSON in the exact format shown.

CRITICAL FORMATTING RULES:
1. "description" in work_experience MUST ALWAYS be an array of strings
2. "languages" and "certificates" should be arrays when data exists, empty arrays [] when not found
3. Extract ALL skills into a single flat array
4. For years_of_experience: Calculate ONLY from first job start to latest job end
5. Include "file_name" field at the beginning

EXAMPLES:

Example 1 Output:
{
  "file_name": "john_smith_cv.pdf",
  "name": "John Smith",
  "email": "john.smith@email.com",
  "phone": "+1-555-123-4567",
  "location": "not found",
  "summary": "Software Engineer with 5 years of experience in web development and team leadership",
  "years_of_experience": 5,
  "education": [
    {
      "degree": "BS Computer Science",
      "institution": "MIT",
      "year": "2018",
      "field_of_study": "Computer Science"
    }
  ],
  "work_experience": [
    {
      "company": "StartupCo",
      "job_title": "Software Developer",
      "start_date": "2019",
      "end_date": "2021",
      "description": ["Built web applications using React and Node.js"]
    },
    {
      "company": "Tech Corp",
      "job_title": "Senior Developer",
      "start_date": "2021",
      "end_date": "Present",
      "description": ["Led team of 5 developers", "implemented microservices architecture"]
    }
  ],
  "skills": ["Python", "JavaScript", "React", "Leadership"],
  "languages": [],
  "certificates": []
}

Example 2 Output:
{
  "file_name": "maria_garcia_resume.pdf",
  "name": "Maria Garcia",
  "email": "maria.garcia@company.com",
  "phone": "not found",
  "location": "Madrid, Spain",
  "summary": "Data Analyst with 4 years of experience in data analysis and statistical modeling",
  "years_of_experience": 4,
  "education": [
    {
      "degree": "Master in Data Science",
      "institution": "Universidad Complutense",
      "year": "2020",
      "field_of_study": "Data Science"
    }
  ],
  "work_experience": [
    {
      "company": "DataCorp",
      "job_title": "Junior Analyst",
      "start_date": "2020",
      "end_date": "2022",
      "description": ["Data analysis and reporting"]
    },
    {
      "company": "Analytics Plus",
      "job_title": "Senior Analyst",
      "start_date": "2022",
      "end_date": "Present",
      "description": ["Advanced statistical analysis and modeling"]
    }
  ],
  "skills": ["Python", "SQL", "Tableau", "Statistical Analysis"],
  "languages": ["Spanish (Native)", "English (Fluent)"],
  "certificates": ["Google Analytics Certified", "Python for Data Science"]
}

Now extract from the provided CV following the EXACT same format. Return ONLY the JSON object."""

    def extract_cv_data(self, cv_text: str, file_name: str) -> Optional[Dict[str, Any]]:
        """Extract structured data from CV text"""
        try:
            messages = [
                {"role": "system", "content": self.system_prompt},
                {"role": "user", "content": f"File name: {file_name}\n\nExtract all relevant information from this CV and return in JSON format:\n\n{cv_text}"}
            ]
            
            print("Extracting structured data using LLM...")
            response = self.pipe(
                messages, 
                max_new_tokens=3000, 
                temperature=0.0, 
                do_sample=False
            )
            
            generated_text = response[0]['generated_text']
            model_answer = generated_text[-1]['content']
            
            return self._clean_and_parse_json(model_answer)
        
        except Exception as e:
            print(f"Error in LLM extraction: {e}")
            return None
    
    def _clean_and_parse_json(self, text: str) -> Optional[Dict[str, Any]]:
        """Clean LLM output and parse JSON"""
        try:
            # Remove thinking tags
            text = re.sub(r'<think>.*?</think>', '', text, flags=re.DOTALL)
            
            # Extract JSON
            start = text.find('{')
            end = text.rfind('}')
            
            if start != -1 and end != -1:
                json_text = text[start:end+1]
                return json.loads(json_text)
            
            return None
            
        except json.JSONDecodeError as e:
            print(f"JSON parsing error: {e}")
            print("Raw output:", text)
            return None
        except Exception as e:
            print(f"Error cleaning JSON: {e}")
            return None