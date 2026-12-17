# Tests de l'interface (webapp-testing)

Teste `index.html` dans un vrai navigateur (Playwright) **sans toucher aux données Supabase** :
le client Supabase est remplacé par un faux client (`mock_supabase.js`).

    pip install playwright
    python3 tests/test_planning.py index.html tests/captures

Vérifie : affichage de la semaine, navigation, connexion admin (refus d'un mauvais mot de passe),
ajout d'une affectation avec tonnage, sauvegarde, relecture, filtre agent, affichage mobile,
absence d'erreur JavaScript. Les captures d'écran sont écrites dans `tests/captures/`.
