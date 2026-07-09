# Démonstrateur d’analyse métabolomique

Ce dépôt contient une petite application web locale, développée avec Python et Streamlit, pour montrer comment importer un fichier Excel de données métabolomiques et générer rapidement des visualisations interactives.

L’application est volontairement simple : elle ne contient ni base de données, ni authentification, ni service externe. Elle sert uniquement de démonstrateur pédagogique.

## Installation

Depuis la racine du projet, installez les dépendances Python :

```bash
pip install -r requirements.txt
```

## Lancement de l’application

Démarrez l’interface Streamlit avec :

```bash
streamlit run main.py
```

L’application s’ouvre ensuite dans votre navigateur.

## Utilisation

1. Importez un fichier Excel au format `.xlsx` ou `.xls` depuis la barre latérale.
2. Si le fichier contient plusieurs feuilles, choisissez la feuille à analyser.
3. Vérifiez l’aperçu des données : nom du fichier, dimensions et 20 premières lignes.
4. Sélectionnez les colonnes à utiliser pour le graphique : axe X, axe Y, couleur/groupe et séparation éventuelle.
5. Choisissez le type de graphique souhaité.

Le graphique est mis à jour automatiquement lorsque les paramètres changent.

## Fichier Excel d’exemple

Un jeu de données de démonstration est fourni sous forme CSV lisible dans :

```text
data/exemple_metabolomique.csv
```

L'application génère localement le classeur Excel attendu dans :

```text
data/exemple_metabolomique.xlsx
```

Il contient des mesures fictives de métabolites pour différents groupes, temps, répliques et lots, avec notamment les colonnes `Sample_ID`, `Groupe`, `Temps_h`, `Lactate_mM`, `Glucose_mM`, `ATP_relative` et `NADH_relative`.

Dans l’application, un bouton permet de télécharger directement ce fichier d’exemple. La visualisation par défaut utilise `Temps_h` en axe X, `Lactate_mM` en axe Y et `Groupe` comme couleur.

## Note sur les fichiers binaires

Le fichier `.xlsx` est un classeur Excel binaire/zip : certaines interfaces de revue de code ne peuvent donc pas afficher son contenu ligne par ligne et indiquent que les fichiers binaires ne sont pas pris en charge.

Pour éviter ce problème dans la revue de code, le classeur `.xlsx` n'est pas versionné directement. Seule la donnée source CSV est versionnée :

```text
data/exemple_metabolomique.csv
```

Si besoin, vous pouvez régénérer le classeur Excel à partir de ce CSV avec :

```bash
python scripts/generer_exemple_excel.py
```
