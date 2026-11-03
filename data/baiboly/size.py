import os
import json

# Chemin vers ton dossier actuel
BASE_DIR = r"E:\School\Project\nouv-projet\mofonaina-app\data\baiboly"
JSON_FILE = os.path.join(BASE_DIR, "bible_versions.json")

def format_size(size_in_bytes):
    """Convertit les octets en Mégaoctets (Mo) avec 1 chiffre après la virgule"""
    size_in_mb = size_in_bytes / (1024 * 1024)
    return f"{size_in_mb:.1f} Mo"

def trouver_fichier_local(lang, version_dict):
    v_id = version_dict.get("id")
    url = version_dict.get("url", "")
    
    # Méthode 1 : Déduire depuis l'URL GitHub
    if url and "/data/baiboly/" in url:
        # Extrait la partie après "/data/baiboly/" (ex: "other_version/bible_fra_lsg.json")
        rel_path = url.split("/data/baiboly/")[-1]
        # Remplace les / du web par les \ de Windows
        rel_path = rel_path.replace("/", os.sep)
        candidate = os.path.join(BASE_DIR, rel_path)
        if os.path.exists(candidate):
            return candidate

    # Méthode 2 : Fallbacks pour les versions par défaut (URL vide ou bizarre)
    defaults = {"mg": "prot", "fr": "ost", "en": "net"}
    if defaults.get(lang) == v_id:
        candidate = os.path.join(BASE_DIR, f"bible_{lang}.json")
        if os.path.exists(candidate):
            return candidate
            
    # Méthode 3 : Fallbacks manuel dans other_version
    lang_map = {"fr": "fra", "en": "eng"}
    if lang in lang_map:
        candidate = os.path.join(BASE_DIR, "other_version", f"bible_{lang_map[lang]}_{v_id}.json")
        if os.path.exists(candidate):
            return candidate

    return None

def update_bible_sizes():
    if not os.path.exists(JSON_FILE):
        print(f"❌ Fichier introuvable : {JSON_FILE}")
        return

    with open(JSON_FILE, 'r', encoding='utf-8') as f:
        data = json.load(f)

    print("🔍 Analyse des fichiers en cours...\n")

    # Parcourir chaque langue (mg, fr, en)
    for lang, lang_data in data.get("languages", {}).items():
        versions = lang_data.get("versions", [])
        
        # Parcourir chaque version dans la langue
        for version in versions:
            v_name = version.get("name")
            
            file_path = trouver_fichier_local(lang, version)
            
            if file_path:
                size_bytes = os.path.getsize(file_path)
                formatted_size = format_size(size_bytes)
                
                # Ajouter ou mettre à jour la clé 'size'
                version['size'] = formatted_size
                print(f"✅ {v_name:<25} -> {formatted_size}")
            else:
                version['size'] = "Inconnu"
                print(f"⚠️ {v_name:<25} -> Fichier introuvable !")

    # Sauvegarder les modifications dans bible_versions.json
    with open(JSON_FILE, 'w', encoding='utf-8') as f:
        json.dump(data, f, indent=2, ensure_ascii=False)

    print("\n🎉 Mise à jour terminée ! Le fichier bible_versions.json a été modifié.")

if __name__ == "__main__":
    update_bible_sizes()