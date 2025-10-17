import os
import json
import google.generativeai as genai

try:
    genai.configure(api_key="<API_KEY>")
except AttributeError:
    print("ERROR: Gemini API key not found.")
    print("Please set the GEMINI_API_KEY environment variable.")
    exit()

def read_file(filepath):
    """Reads the content of a text file."""
    with open(filepath, 'r', encoding='utf-8') as f:
        return f.read()

def generate_evaluation(job_description, cv_content, prompt_template):
    prompt = prompt_template.replace("{{JOB_DESCRIPTION}}", job_description)
    prompt = prompt_template.replace("{{CANDIDATE_CV}}", cv_content)

    generation_config = {
        "temperature": 0.2,
        "top_p": 1,
        "top_k": 1,
        "max_output_tokens": 100000,
        "response_mime_type": "application/json",
    }

    model = genai.GenerativeModel(
        model_name="gemini-2.5-flash",
        generation_config=generation_config,
    )

    print("Calling Gemini API...")
    response = model.generate_content(prompt)

    if not hasattr(response, "text") or not response.text:
        print("No valid content returned by Gemini.")
        return None
    try:
        return json.loads(response.text)
    except json.JSONDecodeError:
        print("Failed to parse JSON. Raw response:")
        print(response.text)
        return None
def save_json(data, filepath):
    """Saves the dictionary as a JSON file."""
    with open(filepath, 'w', encoding='utf-8') as f:
        json.dump(data, f, indent=4, ensure_ascii=False)

def generate_markdown_report(data, filepath):
    """Generates a Markdown report from the JSON data."""
    report = f"""
# CV Evaluation Report

## Overall Match Score: {data['match_score']}/100

### Verdict: {data['verdict'].title()}

---

### Summary
{data['summary']}

---

### Strengths
"""
    for strength in data['strengths']:
        report += f"- {strength}\n"

    report += "\n---\n\n### Missing Requirements\n"
    for missing in data['missing_requirements']:
        report += f"- {missing}\n"

    with open(filepath, 'w', encoding='utf-8') as f:
        f.write(report)

def main():
    """Main function to process all CVs."""
    if not os.path.exists("outputs"):
        os.makedirs("outputs")

    # File paths
    jd_path = "sample_inputs/jd.txt"
    cv_paths = [
        "sample_inputs/cv1.txt",
        "sample_inputs/cv2.txt",
        "sample_inputs/cv3.txt",
    ]
    prompt_path = "prompt.md"

    # Read the job description and prompt template
    try:
        job_description = read_file(jd_path)
        prompt_template = read_file(prompt_path)
    except FileNotFoundError as e:
        print(f"Error: Could not find a required file: {e.filename}")
        return

    # Process each CV
    for i, cv_path in enumerate(cv_paths, 1):
        print(f"\n--- Processing {cv_path} ---")
        try:
            cv_content = read_file(cv_path)
        except FileNotFoundError:
            print(f"Warning: CV file not found at {cv_path}. Skipping.")
            continue

        try:
            evaluation_json = generate_evaluation(job_description, cv_content, prompt_template)
            if evaluation_json is None:
                print(f"Skipping {cv_path} due to invalid response.")
                continue
            json_output_path = f"outputs/cv{i}.json"
            save_json(evaluation_json, json_output_path)
            print(f"Successfully saved JSON to {json_output_path}")

            report_output_path = f"outputs/cv{i}_report.md"
            generate_markdown_report(evaluation_json, report_output_path)
            print(f"Successfully saved report to {report_output_path}")

        except Exception as e:
            print(f"An error occurred while processing {cv_path}: {e}")

    print("\n--- All CVs processed. ---")


if __name__ == "__main__":
    main()
