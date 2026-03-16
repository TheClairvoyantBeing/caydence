import os
import datetime
from .utils import save_json, load_json, ensure_dir, slugify, logger

class ProjectManager:
    def __init__(self, projects_root="projects"):
        self.projects_root = projects_root
        ensure_dir(self.projects_root)

    def create_project(self, title, source_url):
        """Initializes a new project folder and metadata."""
        date_str = datetime.date.today().strftime("%Y-%m-%d")
        slug = slugify(title)
        
        # Find next available ID
        existing = os.listdir(self.projects_root)
        project_ids = [int(d.split('_')[0]) for d in existing if d.split('_')[0].isdigit()]
        next_id = max(project_ids + [0]) + 1
        
        folder_name = f"{next_id:03d}_{slug}_{date_str}"
        project_path = os.path.join(self.projects_root, folder_name)
        ensure_dir(project_path)
        
        metadata = {
            "id": next_id,
            "title": title,
            "source_url": source_url,
            "created_at": str(datetime.datetime.now()),
            "status": "discovered",
            "path": project_path,
            "voice_gender": "male", # default
            "scenario": "horror"    # default
        }
        
        save_json(os.path.join(project_path, "metadata.json"), metadata)
        logger.info(f"Project directory created at {project_path}")
        return project_path, metadata

    def update_metadata(self, project_path, updates):
        """Updates metadata.json with new values."""
        metadata_path = os.path.join(project_path, "metadata.json")
        metadata = load_json(metadata_path)
        metadata.update(updates)
        save_json(metadata_path, metadata)
        return metadata

    def get_project_metadata(self, project_path):
        return load_json(os.path.join(project_path, "metadata.json"))

    def list_projects(self):
        projects = []
        if not os.path.exists(self.projects_root):
            return projects
        for d in os.listdir(self.projects_root):
            p = os.path.join(self.projects_root, d)
            if os.path.isdir(p):
                meta_path = os.path.join(p, "metadata.json")
                if os.path.exists(meta_path):
                    meta = self.get_project_metadata(p)
                    if meta:
                        projects.append(meta)
        return sorted(projects, key=lambda x: x.get('id', 0))
