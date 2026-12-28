---
# Modèle vibe-coding 4.8
paths:
  - "**/tests/**"
---
# Tests

- Dans tests/, jamais dans src/. Données anonymisées, réelles ou fictives selon le sujet « données ». Date fixée, ordre explicite. Un test attend une condition, jamais une durée.
- Règle métier non tranchée par la donnée : test ignoré marqué ARBITRAGE.
- Test à données locales ou à secret : nommé dans tests/locaux.txt, que la CI saute. Jamais supprimé.
