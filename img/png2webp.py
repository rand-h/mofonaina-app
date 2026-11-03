from pathlib import Path
from PIL import Image, UnidentifiedImageError

def convertir_renommer_supprimer(qualite=80):
    dossier_racine = Path(__file__).parent
    
    print(f"📂 Racine du projet : {dossier_racine}")
    print("⚠️  ATTENTION : Renommage (1.webp, 2.webp...) et suppression des originaux.")
    print("------------------------------------------------")

    # Initialise Pillow pour charger tous les formats pris en charge
    Image.init()
    # Récupère dynamiquement TOUTES les extensions d'images reconnues par Pillow (ex: .bmp, .gif, .tiff, etc.)
    extensions_valides = {ext.lower() for ext in Image.EXTENSION}
    
    # On retire le .webp pour ne pas écraser ni traiter les fichiers déjà convertis
    if '.webp' in extensions_valides:
        extensions_valides.remove('.webp')
    
    # 1. On liste TOUS les sous-dossiers (et le dossier racine lui-même)
    tous_les_dossiers = [dossier_racine] + [x for x in dossier_racine.rglob('*') if x.is_dir()]

    for dossier_courant in tous_les_dossiers:
        
        # 2. On récupère toutes les images de ce dossier spécifique
        images_a_traiter = [
            f for f in dossier_courant.iterdir() 
            if f.is_file() and f.suffix.lower() in extensions_valides
        ]

        # S'il n'y a pas d'images ici, on passe au dossier suivant
        if not images_a_traiter:
            continue

        print(f"   Traitement du dossier : {dossier_courant.relative_to(dossier_racine)}")
        
        # 3. On TRIE les images pour que l'ordre 1, 2, 3 suive l'ordre alphabétique original
        images_a_traiter.sort()

        compteur = 1

        for fichier_original in images_a_traiter:
            try:
                nouveau_nom = dossier_courant / f"{compteur}.webp"

                # Conversion
                with Image.open(fichier_original) as img:
                    
                    # Convertir le mode si nécessaire (WebP supporte surtout RGB et RGBA)
                    # Cela évite les erreurs avec les GIF (mode P) ou les images d'impression (CMYK)
                    if img.mode not in ('RGB', 'RGBA'):
                        if 'transparency' in img.info or img.mode in ('P', 'LA', 'PA'):
                            img = img.convert('RGBA')
                        else:
                            img = img.convert('RGB')

                    img.save(nouveau_nom, format="webp", quality=qualite)
                
                # Suppression de l'original
                fichier_original.unlink()
                
                compteur += 1

            except UnidentifiedImageError:
                print(f"⚠️  Ignoré : {fichier_original.name} n'est pas une image valide.")
            except Exception as e:
                print(f"❌ Erreur sur {fichier_original.name} : {e}")

        print(f"   ✅ {compteur - 1} images converties et renommées.")

    print("------------------------------------------------")
    print("🎉 Terminé !")

if __name__ == "__main__":
    convertir_renommer_supprimer()