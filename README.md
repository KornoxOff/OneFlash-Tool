# OneFlash Tool

Interface Windows de diagnostic et maintenance Android, thème violet/noir.

## Démarrage
1. Installer Python 3.10 ou plus récent.
2. Ouvrir un terminal dans le dossier du projet.
3. Installer les dépendances :
   ```powershell
   py -m pip install -r requirements.txt
   ```
4. Lancer :
   ```powershell
   py main.py
   ```

## Outils externes
- **ADB / Fastboot** : installer Android SDK Platform-Tools et configurer les chemins dans Settings, ou ajouter `adb.exe` et `fastboot.exe` au PATH.
- **SCRCPY** : installer scrcpy et configurer `scrcpy.exe` dans Settings.
- **OTA Extractor** : installer `payload-dumper-go` et configurer son exécutable. L'extracteur attend la syntaxe `payload-dumper-go -o DOSSIER FICHIER.zip`.
- **EDL VIP** : la page EDL demande un backend `edl.py` qui expose les options `--vip`, `--vip-digest` et `--vip-sign`, un port Qualcomm 9008, le Firehose exact, un digest VIP signé et une signature fournis avec un paquet/accès autorisé. Le moteur EDL standard peut ne pas inclure ces options.

## Créer un exécutable Windows
Lancer `build_windows.bat`. Le fichier sera généré dans `dist\OneFlashTool.exe`.

## Important
Le flash Fastboot est une opération à risque : vérifier le modèle exact, la variante, la version du firmware, le slot et la partition avant de confirmer. Ne jamais flasher un fichier trouvé au hasard.
Le menu EDL de cette version effectue uniquement une détection informative des ports série. Le flash Qualcomm EDL nécessite des fichiers/programmers et autorisations spécifiques au modèle ; il n'est volontairement pas automatisé ici.
Les commandes sont exécutées localement sur le PC. OneFlash Tool ne contourne pas les protections constructeur ni les mécanismes d'autorisation.

## EDL PJX110 — limites importantes
La page EDL peut analyser un dossier firmware extrait, détecter les ports Qualcomm 9008, vérifier la présence des fichiers Firehose/rawprogram/patch, tester que le backend annonce les options VIP, lire la GPT et lancer un jeu QFIL sélectionné. Elle ne fabrique pas de digest ni de signature OEM, ne contourne pas l'authentification constructeur et ne peut pas garantir qu'un paquet accepte le téléphone.

La prise en charge VIP référencée est décrite dans la PR expérimentale bkerler/edl #829 : https://github.com/bkerler/edl/pull/829. À la date de préparation de cette version, la PR est ouverte et les essais publiés mentionnent un OnePlus 12 (SM8650), pas une validation complète sur PJX110. Ne considère donc pas cette intégration comme testée sur ton téléphone.

Le catalogue d'archive consulté référence un paquet PJX110 `PJX110domestic_11_16.0.3.500CN01_2026012020200204.zip` comprenant notamment `prog_firehose_ddr.elf`, `rawprogram0..5.xml`, `patch0..5.xml` et deux fichiers `DigestsToSign_...`. Ces fichiers `DigestsToSign` ne doivent pas être renommés arbitrairement en `Digest.elf` ou `Sign.bin` : la page OneFlash exige les artefacts VIP effectivement valides pour ton paquet et ton appareil. Vérifie impérativement le niveau anti-rollback avant toute écriture.
