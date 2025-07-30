"""Data validation, cleaning, and years of experience calculation"""
from datetime import datetime
from dateutil import parser
import re
import json
from typing import Dict, Any, List, Optional


class DataProcessor:
    def __init__(self, gap_threshold_months: int = 6):
        self.gap_threshold_months = gap_threshold_months
        self.education_keywords = ['intern', 'student', 'teaching assistant', 'research assistant']
    
    def process_cv_data(self, raw_data: Dict[str, Any], file_name: str) -> Optional[Dict[str, Any]]:
        """Main processing pipeline"""
        if not raw_data:
            return None
        
        try:
            print("Processing and validating CV data...")
            
            # Step 1: Validate and fix JSON structure
            validated_data = self._validate_and_fix_json(raw_data, file_name)
            
            # Step 2: Calculate years of experience
            if validated_data and "work_experience" in validated_data:
                calculated_years = self._calculate_years_of_experience(validated_data["work_experience"])
                validated_data["years_of_experience"] = calculated_years
            
            return validated_data
        
        except Exception as e:
            print(f"Error processing CV data: {e}")
            return None
    
    def _validate_and_fix_json(self, extracted_data: Dict[str, Any], file_name: str) -> Dict[str, Any]:
        """Fix common formatting issues and ensure proper structure"""
        if not isinstance(extracted_data, dict):
            return {}

        # Ensure file_name is included
        if "file_name" not in extracted_data:
            extracted_data["file_name"] = file_name

        # Reorder fields with file_name first
        ordered_data = {"file_name": extracted_data["file_name"]}
        field_order = ["name", "email", "phone", "location", "summary", "years_of_experience",
                       "education", "work_experience", "skills", "languages", "certificates"]

        for field in field_order:
            if field in extracted_data:
                ordered_data[field] = extracted_data[field]

        # Fix work experience descriptions - ensure array format
        self._fix_work_experience_descriptions(ordered_data)
        
        # Fix arrays - convert "not found" to empty arrays
        self._fix_array_fields(ordered_data)
        
        # Flatten nested skills
        self._fix_skills_field(ordered_data)

        return ordered_data
    
    def _fix_work_experience_descriptions(self, data: Dict[str, Any]) -> None:
        """Ensure work experience descriptions are arrays"""
        if "work_experience" in data and isinstance(data["work_experience"], list):
            for job in data["work_experience"]:
                if "description" in job:
                    if isinstance(job["description"], str):
                        if "•" in job["description"]:
                            job["description"] = [desc.strip() for desc in job["description"].split("•") if desc.strip()]
                        elif "\n" in job["description"]:
                            job["description"] = [desc.strip() for desc in job["description"].split("\n") if desc.strip()]
                        else:
                            job["description"] = [job["description"]]
                    elif not isinstance(job["description"], list):
                        job["description"] = [str(job["description"])]
    
    def _fix_array_fields(self, data: Dict[str, Any]) -> None:
        """Convert 'not found' to empty arrays"""
        array_fields = ["languages", "certificates", "skills", "education", "work_experience"]
        for field in array_fields:
            if field in data and data[field] == "not found":
                data[field] = []
    
    def _fix_skills_field(self, data: Dict[str, Any]) -> None:
        """Flatten nested skills"""
        if "skills" in data and isinstance(data["skills"], dict):
            all_skills = []
            for category in data["skills"].values():
                if isinstance(category, list):
                    all_skills.extend(category)
                elif isinstance(category, str):
                    all_skills.append(category)
            data["skills"] = all_skills

    def _parse_date(self, date_str):
        """Parse various date formats to datetime object"""
        if not date_str or date_str.lower() in ['present', 'current', 'ongoing']:
            return datetime.now()

        date_str = str(date_str).strip()

        try:
            if re.match(r'\d{1,2}/\d{4}', date_str):
                month, year = date_str.split('/')
                return datetime(int(year), int(month), 1)
            elif re.match(r'\d{1,2}/\d{2}', date_str):
                month, year = date_str.split('/')
                full_year = 2000 + int(year) if int(year) < 50 else 1900 + int(year)
                return datetime(full_year, int(month), 1)
            elif re.match(r'^\d{4}$', date_str):
                return datetime(int(date_str), 1, 1)
            else:
                return parser.parse(date_str, default=datetime(datetime.now().year, 1, 1))
        except Exception as e:
            print(f"Error parsing date '{date_str}': {e}")
            return None

    def _calculate_years_of_experience(self, work_experience):
        """Calculate years of professional experience using timeline analysis"""
        if not work_experience:
            return 0

        # Create timeline
        timeline = self._create_professional_timeline(work_experience)
        
        if not timeline:
            return 0

        # Get only professional periods
        professional_periods = [p for p in timeline if p['is_professional']]

        if not professional_periods:
            return 0

        # Find the earliest start date among all professional roles
        earliest_start = min(p['start'] for p in professional_periods)
        current_date = datetime.now()

        # Calculate experience from earliest start to PRESENT
        total_months = (current_date.year - earliest_start.year) * 12 + (current_date.month - earliest_start.month)
        years_experience = round(total_months / 12)

        return max(years_experience, 0)

    def _create_professional_timeline(self, work_experience):
        """Create a timeline of all professional positions"""
        timeline_periods = []

        for job in work_experience:
            if not job.get('start_date') or not job.get('end_date'):
                continue

            start_date = self._parse_date(job['start_date'])
            end_date = self._parse_date(job['end_date'])

            if not start_date or not end_date:
                continue

            # Determine if this is a professional role vs education/intern
            job_title = job.get('job_title', '').lower()
            company = job.get('company', '').lower()

            is_professional = True

            if any(keyword in job_title or keyword in company for keyword in self.education_keywords):
                if 'teacher' in job_title or 'instructor' in job_title:
                    is_professional = True
                elif 'intern' in job_title or 'student' in job_title:
                    is_professional = False

            timeline_periods.append({
                'start': start_date,
                'end': end_date,
                'job_title': job.get('job_title', ''),
                'company': job.get('company', ''),
                'is_professional': is_professional
            })

        # Sort by start date
        timeline_periods.sort(key=lambda x: x['start'])
        return timeline_periods

    def save_json(self, data: Dict[str, Any], file_path: str) -> bool:
        """Save data as JSON file"""
        try:
            with open(file_path, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
            print(f"Results saved to: {file_path}")
            return True
        except Exception as e:
            print(f"Error saving JSON: {e}")
            return False