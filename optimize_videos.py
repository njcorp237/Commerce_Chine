#!/usr/bin/env python3
"""
Script d'optimisation des vidéos pour la lecture web
Convertit les vidéos MP4 en WebM pour meilleure compression et compatibilité
"""

import os
import subprocess
import sys
from pathlib import Path

# Chemins
VIDEO_DIR = Path(__file__).parent / "commerce" / "commerce" / "static" / "videos"
VIDEOS_TO_CONVERT = [
    "aeroport_activity.mp4",
    "port_activity.mp4",
    "port_activity2.mp4"
]

def check_ffmpeg():
    """Vérifie si FFmpeg est installé"""
    try:
        subprocess.run(['ffmpeg', '-version'], capture_output=True, check=True)
        return True
    except (subprocess.CalledProcessError, FileNotFoundError):
        return False

def convert_to_webm(input_file, output_file):
    """Convertit une vidéo MP4 en WebM avec qualité optimisée"""
    print(f"  Conversion en cours : {input_file} → {output_file}")
    
    # Paramètres d'optimisation pour WebM
    # crf: 30-45 (30=qualité haute, 45=qualité basse mais très petit)
    # deadline: good/best (best = meilleure compression mais plus lent)
    cmd = [
        'ffmpeg',
        '-i', str(input_file),
        '-c:v', 'libvpx-vp9',
        '-crf', '35',  # Qualité balance (bon pour fond d'écran)
        '-b:v', '0',   # Bitrate variable
        '-c:a', 'libopus',
        '-b:a', '64k',
        '-deadline', 'good',
        '-threads', '4',
        str(output_file),
        '-y'  # Overwrite output file
    ]
    
    try:
        subprocess.run(cmd, capture_output=True, check=True)
        input_size = os.path.getsize(input_file) / (1024*1024)
        output_size = os.path.getsize(output_file) / (1024*1024)
        compression = ((input_size - output_size) / input_size) * 100
        print(f"  ✓ Succès : {input_size:.2f}MB → {output_size:.2f}MB (compression: {compression:.1f}%)")
        return True
    except subprocess.CalledProcessError as e:
        print(f"  ✗ Erreur lors de la conversion : {e}")
        return False

def main():
    print("=" * 60)
    print("Optimisateur vidéo pour le web")
    print("=" * 60)
    
    # Vérifier FFmpeg
    if not check_ffmpeg():
        print("\n⚠️  ERREUR : FFmpeg n'est pas installé")
        print("\nInstallation recommandée :")
        print("  Windows : choco install ffmpeg  (ou télécharger depuis ffmpeg.org)")
        print("  Mac : brew install ffmpeg")
        print("  Linux : sudo apt-get install ffmpeg")
        return False
    
    print("\n✓ FFmpeg détecté\n")
    
    # Vérifier le répertoire vidéo
    if not VIDEO_DIR.exists():
        print(f"❌ Répertoire vidéo introuvable : {VIDEO_DIR}")
        return False
    
    print(f"Répertoire vidéo : {VIDEO_DIR}\n")
    
    # Parcourir et convertir
    converted_count = 0
    skipped_count = 0
    
    for video_name in VIDEOS_TO_CONVERT:
        input_path = VIDEO_DIR / video_name
        output_path = VIDEO_DIR / video_name.replace('.mp4', '.webm')
        
        if not input_path.exists():
            print(f"⚠️  Non trouvé : {video_name}")
            skipped_count += 1
            continue
        
        if output_path.exists():
            print(f"⊘ Déjà converti : {video_name} → {output_path.name}")
            skipped_count += 1
            continue
        
        print(f"\n📹 Traitement : {video_name}")
        if convert_to_webm(input_path, output_path):
            converted_count += 1
        else:
            print(f"  ✗ Échec de la conversion")
    
    # Résumé
    print("\n" + "=" * 60)
    print(f"Résumé : {converted_count} converties, {skipped_count} ignorées/existantes")
    print("=" * 60)
    
    if converted_count > 0:
        print("\n✓ Les vidéos WebM sont maintenant disponibles !")
        print("  Le navigateur utilisera WebM en priorité (plus léger)")
        print("  Fallback MP4 disponible pour les anciens navigateurs")
    
    return True

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
