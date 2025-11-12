    def _handle_project_creation(self, intent: Dict) -> Dict[str, Any]:
        project_type = intent.get("project_type", "general")
        description = intent.get("description", "")
        project_id = f"{project_type}_{uuid.uuid4().hex[:8]}"

        dependencies = self._suggest_dependencies(project_type)
        install_commands = "\n".join([f"pip install {dep}" for dep in dependencies])

        response_message = f"""
📋 **Project Baru: {project_id}**

Tipe: {project_type}
Deskripsi: {description}

🔧 **Dependencies yang dibutuhkan:**
```bash
{install_commands}
⚠️ PENTING: Silakan install dependencies di terminal VPS Anda terlebih dahulu sebelum melanjutkan. Setelah selesai install, ketik: "lanjut coding {project_id}" """ try: project_dict = create_project( user_id=self.user_id, project_id=project_id, name=f"{project_type.replace('_', ' ').title()}", description=description, dependencies=dependencies ) self.log_action("project_created", project_id) return { "status": "success", "message": response_message, "data": { "project_id": project_id, "dependencies": dependencies, "next_step": f"lanjut coding {project_id}" } } except Exception as e: self.log_error("project_creation_failed", str(e)) return {"status": "error", "message": f"❌ Gagal membuat project: {str(e)}"} EOF
