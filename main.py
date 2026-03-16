import argparse
import os
import sys
import json
import subprocess
from pathlib import Path
from src.manager import ProjectManager
from src.generator import ScriptGenerator
from src.synthesizer import VoiceSynthesizer
from src.utils import logger, ensure_dir, load_dotenv

def check_environment():
    """Enterprise-grade env validation and auto-venv switch."""
    # 1. Check if we are already in the venv
    if "venv" not in sys.prefix.lower():
        venv_python = os.path.join(os.getcwd(), "venv", "Scripts", "python.exe")
        if os.path.exists(venv_python):
            logger.info("📡 Non-venv execution detected. Intercepting and restarting via local venv...")
            # Re-run the current script using the venv python
            subprocess.run([venv_python] + sys.argv)
            sys.exit(0)
    
    # 2. Hard version check
    if sys.version_info.major != 3 or sys.version_info.minor != 11:
        print(f"❌ CRITICAL ERROR: Python 3.11 is required. You are using {sys.version.split()[0]}.")
        print("Please run: ./setup.bat and ensure you use the 'venv'.")
        sys.exit(1)

def process_single_task(manager, generator, synthesizer, title, idea_or_text, duration, gender, is_manual_script=False):
    """Failsafe autonomous processing for a single story."""
    try:
        source_type = "manual_file" if is_manual_script else "manual_idea"
        path, meta = manager.create_project(title, source_type)
        manager.update_metadata(path, {"voice_gender": gender, "duration": duration, "status": "initializing"})
        
        # 1. Script Generation
        if is_manual_script:
            script = generator._sanitize_text(idea_or_text)
        else:
            print(f"\n🧠 [AUTONOMOUS] Generating script for: {title}")
            script = generator.generate_script(title, idea_or_text, duration_min=duration)
            if not script or "Error" in script:
                raise Exception("Nemotron script generation failed.")
        
        with open(os.path.join(path, "script.txt"), "w", encoding="utf-8") as f:
            f.write(script)
        
        # 2. Metadata Generation (with fallback)
        print(f"✨ [AUTONOMOUS] Generating SEO assets...")
        meta_assets = generator.generate_metadata(script)
        with open(os.path.join(path, "description.txt"), "w", encoding="utf-8") as f:
            f.write(meta_assets.get("description", "No description generated."))
        
        # 3. Voice Synthesis
        print(f"🎙️ [AUTONOMOUS] Synthesizing {gender} voiceover...")
        output_wav = os.path.join(path, "audio.wav")
        success = synthesizer.synthesize_script(script, output_wav, gender=gender)
        
        if success:
            manager.update_metadata(path, {"status": "completed"})
            print(f"✅ [SUCCESS] Project {meta['id']} finished: {path}\n")
        else:
            manager.update_metadata(path, {"status": "partially_completed_no_audio"})
            print(f"⚠️ [WARNING] Project {meta['id']} finished WITHOUT audio. Check dependencies.\n")
            
        return success
    except Exception as e:
        logger.error(f"Autonomous process failed for '{title}': {e}")
        print(f"❌ [FAILED] Skipping '{title}' due to error. Check pipeline.log.")
        return False

def main():
    check_environment()
    load_dotenv()
    parser = argparse.ArgumentParser(description="YouTube Story Pipeline — Enterprise Edition 🎙️🚀")
    subparsers = parser.add_subparsers(dest="command", help="Commands")

    # Command: Generate
    gen_parser = subparsers.add_parser("generate", help="Draft and synthesize a story from an idea")
    gen_parser.add_argument("--title", required=True)
    gen_parser.add_argument("--idea", required=True)
    gen_parser.add_argument("--duration", type=int, default=30)
    gen_parser.add_argument("--gender", choices=["male", "female"], default="male")

    # Command: Batch
    batch_parser = subparsers.add_parser("batch", help="Process multiple ideas from a JSON file")
    batch_parser.add_argument("file", help="Path to ideas.json")
    batch_parser.add_argument("--gender", choices=["male", "female"], default="male")
    batch_parser.add_argument("--duration", type=int, default=30)

    # Command: From-Script
    script_parser = subparsers.add_parser("from-script", help="Process an existing text script")
    script_parser.add_argument("file")
    script_parser.add_argument("--title")
    script_parser.add_argument("--gender", choices=["male", "female"], default="male")

    # Command: Synthesize
    sync_parser = subparsers.add_parser("synthesize", help="Generate audio for an existing ID")
    sync_parser.add_argument("--id", type=int, required=True)
    sync_parser.add_argument("--gender", choices=["male", "female"])

    # Command: Edit
    edit_parser = subparsers.add_parser("edit", help="Edit project files")
    edit_parser.add_argument("id", type=int)
    edit_parser.add_argument("file", choices=["script", "metadata", "description"])

    args = parser.parse_args()
    if not args.command:
        parser.print_help()
        return

    manager = ProjectManager()
    generator = ScriptGenerator()
    synthesizer = VoiceSynthesizer()

    if args.command == "generate":
        process_single_task(manager, generator, synthesizer, args.title, args.idea, args.duration, args.gender)

    elif args.command == "batch":
        if not os.path.exists(args.file):
            print(f"Error: Batch file {args.file} not found."); return
        with open(args.file, "r", encoding="utf-8") as f:
            tasks = json.load(f)
        print(f"🚀 Starting autonomous batch processing of {len(tasks)} items...")
        for task in tasks:
            process_single_task(
                manager, generator, synthesizer, 
                task.get("title", "Untitled"), 
                task.get("idea", ""), 
                args.duration, args.gender
            )

    elif args.command == "from-script":
        if not os.path.exists(args.file):
            print(f"Error: {args.file} not found."); return
        with open(args.file, "r", encoding="utf-8") as f:
            script = f.read()
        title = args.title or Path(args.file).stem
        process_single_task(manager, generator, synthesizer, title, script, 30, args.gender, is_manual_script=True)

    elif args.command == "synthesize":
        projects = manager.list_projects()
        project = next((p for p in projects if p['id'] == args.id), None)
        if not project:
            print("Error: Project not found."); return
        path = project['path']
        with open(os.path.join(path, "script.txt"), "r", encoding="utf-8") as f:
            script = f.read()
        gender = args.gender or project.get("voice_gender", "male")
        synthesizer.synthesize_script(script, os.path.join(path, "audio.wav"), gender=gender)
        print(f"✅ Audio re-generated for ID {args.id}")

    elif args.command == "edit":
        projects = manager.list_projects()
        project = next((p for p in projects if p['id'] == args.id), None)
        if not project: return
        file_map = {"script": "script.txt", "metadata": "metadata.json", "description": "description.txt"}
        path = os.path.join(project['path'], file_map[args.file])
        if sys.platform == "win32": os.startfile(path)
        else: subprocess.run(["open", path])

if __name__ == "__main__":
    main()
