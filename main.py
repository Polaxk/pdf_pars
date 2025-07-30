"""Main CV extraction pipeline"""
import os
import sys
from src import PDFParser, LLMExtractor, DataProcessor


class CVExtractionPipeline:
    def __init__(self):
        self.pdf_parser = PDFParser()
        self.llm_extractor = LLMExtractor()
        self.data_processor = DataProcessor()
    
    def process_cv(self, pdf_path: str, output_path: str = "extracted_cv_data.json") -> bool:
        """Complete CV processing pipeline"""
        try:
            print(f"Processing: {pdf_path}")
            
            # Step 1: Extract text from PDF
            cv_text = self.pdf_parser.extract_text(pdf_path)
            if not cv_text:
                print("Failed to extract text from PDF")
                return False
            
            # Step 2: Extract structured data using LLM
            file_name = os.path.basename(pdf_path)
            raw_data = self.llm_extractor.extract_cv_data(cv_text, file_name)
            if not raw_data:
                print("Failed to extract structured data")
                return False
            
            # Step 3: Process and validate data
            processed_data = self.data_processor.process_cv_data(raw_data, file_name)
            if not processed_data:
                print("Failed to process data")
                return False
            
            # Step 4: Save results
            if self.data_processor.save_json(processed_data, output_path):
                print(f"CV extraction completed successfully")
                return True
            else:
                print("Failed to save results")
                return False
        
        except Exception as e:
            print(f"Pipeline error: {e}")
            return False
    
    def batch_process(self, cv_folder: str, output_folder: str = "outputs") -> None:
        """Process multiple CVs"""
        if not os.path.exists(cv_folder):
            print(f"CV folder not found: {cv_folder}")
            return
        
        os.makedirs(output_folder, exist_ok=True)
        
        pdf_files = [f for f in os.listdir(cv_folder) if f.lower().endswith('.pdf')]
        
        if not pdf_files:
            print(f"No PDF files found in {cv_folder}")
            return
        
        print(f"Found {len(pdf_files)} PDF files to process")
        
        success_count = 0
        for pdf_file in pdf_files:
            pdf_path = os.path.join(cv_folder, pdf_file)
            output_file = os.path.join(output_folder, f"{os.path.splitext(pdf_file)[0]}.json")
            
            if self.process_cv(pdf_path, output_file):
                success_count += 1
            else:
                print(f"Failed to process: {pdf_file}")
        
        print(f"Batch processing completed: {success_count}/{len(pdf_files)} successful")


def main():
    """Command line interface"""
    if len(sys.argv) < 2:
        print("CV Extraction Pipeline")
        print("Usage:")
        print("  Single CV:  python main.py <pdf_path> [output_path]")
        print("  Batch:      python main.py --batch <cv_folder> [output_folder]")
        print("")
        print("Examples:")
        print("  python main.py CV-Suliman.pdf")
        print("  python main.py CV-Suliman.pdf output.json")
        print("  python main.py --batch cvs/ outputs/")
        return

    pipeline = CVExtractionPipeline()

    # Batch processing
    if sys.argv[1] == "--batch":
        if len(sys.argv) < 3:
            print("Error: Please specify CV folder for batch processing")
            return
        
        cv_folder = sys.argv[2]
        output_folder = sys.argv[3] if len(sys.argv) > 3 else "outputs"
        pipeline.batch_process(cv_folder, output_folder)
        return

    # Single CV processing
    pdf_path = sys.argv[1]
    output_path = sys.argv[2] if len(sys.argv) > 2 else "extracted_cv_data.json"
    
    if not os.path.exists(pdf_path):
        print(f"Error: PDF file not found: {pdf_path}")
        return
    
    success = pipeline.process_cv(pdf_path, output_path)
    
    if not success:
        print("CV extraction failed")


if __name__ == "__main__":
    main()