"""Main entry point for AI Interviewer System"""
from interviewer import Interviewer
from report_generator import ReportGenerator
import sys

def main():
    """Run the AI interviewer"""
    print("\n" + "="*70)
    print("  🎯 AI-DRIVEN AUTOMATED INTERVIEWER")
    print("  For Project Presentations")
    print("="*70)
    
    print("\n📋 Instructions:")
    print("1. Start presenting your project (screen share will be captured)")
    print("2. The system will observe for 30 seconds")
    print("3. Then it will ask you questions about your project")
    print("4. Answer each question (you'll have 10 seconds per answer)")
    print("5. At the end, you'll receive a detailed evaluation report")
    
    input("\n Press ENTER to start the interview...")
    
    # Create interviewer
    interviewer = Interviewer()
    
    try:
        # Start interview (30 seconds observation)
        final_score = interviewer.start_interview(observation_time=30)
        
        # Generate comprehensive report
        print("\n📊 Generating reports...")
        report_data = interviewer.generate_report()
        
        # Create report generator
        report_gen = ReportGenerator()
        
        # Generate reports in multiple formats
        report_gen.generate_html_report(report_data, "interview_report.html")
        report_gen.generate_json_report(report_data, "interview_report.json")
        
        # Display summary
        print("\n" + "="*70)
        print("  📈 INTERVIEW COMPLETE")
        print("="*70)
        print(f"\n  Overall Score: {final_score['overall_score']}/100")
        print(f"  Grade: {final_score['grade']}")
        print(f"  Questions Asked: {final_score['total_questions']}")
        print("\n  Category Scores:")
        for criterion, score in final_score['category_scores'].items():
            print(f"    • {criterion.replace('_', ' ').title()}: {score}/10")
        
        print("\n  📄 Reports generated:")
        print("    • interview_report.html")
        print("    • interview_report.json")
        print("\n" + "="*70)
        
    except KeyboardInterrupt:
        print("\n\n⚠ Interview interrupted by user")
        sys.exit(0)
    except Exception as e:
        print(f"\n\n❌ Error during interview: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)

if __name__ == "__main__":
    main()
