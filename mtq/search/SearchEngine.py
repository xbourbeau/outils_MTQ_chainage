import re
import unicodedata

from difflib import SequenceMatcher
from typing import Dict


class SearchEngine:
    """
    Moteur de recherche approximative pour les noms de couches QGIS.

    - Sans dépendance externe
    - Insensible aux accents et à la casse
    - Recherche multi-mots, indépendamment de leur ordre
    - Correspondance par préfixe
    - Tolérance aux fautes de frappe
    - Classement privilégiant les noms précis et courts
    """

    __slots__ = (
        "dict_index",
        "split_word",
        "dict_facteur_start",
        "_entries"
    )

    def __init__(
        self,
        dict_index: Dict[str, list[str]] = None,
        split_word=False
    ):
        self.dict_facteur_start = {1: 8, 2: 5, 3: 3}

        self.updateSearchingIndex(
            dict_index if dict_index is not None else {},
            split_word
        )

    @staticmethod
    def normalize(text: str) -> str:
        """Normaliser un texte pour la recherche."""

        text = unicodedata.normalize("NFKD", str(text))

        text = "".join(
            char for char in text
            if not unicodedata.combining(char)
        )

        text = text.casefold()
        text = re.sub(r"[^\w\s]", " ", text)

        return " ".join(text.split())

    def setSplitWord(self, split_word):
        self.split_word = bool(split_word)

    def splitWord(self):
        return self.split_word

    def updateSearchingIndex(
        self,
        dict_index: Dict[str, list[str]],
        split_word=False
    ):
        """Reconstruire l'index de recherche."""

        self.setSplitWord(split_word)

        self.dict_index = {}
        self._entries = []

        for key, values in dict_index.items():

            seen = set()

            for text in [key] + list(values):

                normalized = self.normalize(text)

                if not normalized or normalized in seen:
                    continue

                seen.add(normalized)

                self.dict_index.setdefault(
                    normalized, set()
                ).add(key)

                self._entries.append((
                    key,
                    normalized,
                    tuple(normalized.split())
                ))

                # split_word conserve son rôle historique :
                # indexer également les mots individuels.
                if self.split_word:

                    for word in normalized.split():

                        self.dict_index.setdefault(
                            word, set()
                        ).add(key)

    @staticmethod
    def _similarity(a, b):
        """Similarité entre deux chaînes, de 0 à 1."""

        if a == b:
            return 1.0

        if not a or not b:
            return 0.0

        return SequenceMatcher(
            None,
            a,
            b,
            autojunk=False
        ).ratio()

    def _wordScore(self, query_word, choice_word):
        """
        Score de correspondance entre deux mots.

        Retourne une valeur de 0 à 1.
        """

        if query_word == choice_word:
            return 1.0

        # Préfixe exact
        if choice_word.startswith(query_word):

            ratio = len(query_word) / len(choice_word)

            return 0.90 + 0.10 * ratio

        # Sous-chaîne
        if query_word in choice_word:

            ratio = len(query_word) / len(choice_word)

            return 0.75 + 0.10 * ratio

        # Pour les requêtes très courtes, éviter les
        # correspondances approximatives trop permissives.
        if len(query_word) <= 2:
            return 0.0

        similarity = self._similarity(
            query_word,
            choice_word
        )

        # Seuil de tolérance aux fautes
        if similarity >= 0.70:
            return similarity * 0.80

        return 0.0

    def _matchWords(self, query_words, choice_words):
        """
        Associer chaque mot recherché à un mot distinct du choix.

        Retourne :
            - score moyen des mots
            - positions correspondantes

        Les mots peuvent apparaître dans un ordre différent.
        """

        if not query_words or not choice_words:
            return 0.0, []

        # Construire les correspondances possibles.
        candidates = []

        for qi, query_word in enumerate(query_words):

            matches = []

            for ci, choice_word in enumerate(choice_words):

                score = self._wordScore(
                    query_word,
                    choice_word
                )

                if score > 0:
                    matches.append((ci, score))

            matches.sort(
                key=lambda item: item[1],
                reverse=True
            )

            candidates.append(matches)

        # Chercher la meilleure association sans réutiliser
        # un même mot du choix plusieurs fois.
        best_score = 0.0
        best_positions = []

        def assign(index, used, total, positions):

            nonlocal best_score, best_positions

            if index == len(query_words):

                if total > best_score:
                    best_score = total
                    best_positions = positions[:]

                return

            for ci, score in candidates[index]:

                if ci in used:
                    continue

                used.add(ci)
                positions.append(ci)

                assign(
                    index + 1,
                    used,
                    total + score,
                    positions
                )

                positions.pop()
                used.remove(ci)

            # Autoriser un mot non trouvé.
            positions.append(None)

            assign(
                index + 1,
                used,
                total,
                positions
            )

            positions.pop()

        assign(0, set(), 0.0, [])

        return (
            best_score / len(query_words),
            best_positions
        )

    def searchScore(self, query, choice, **kwargs):
        """
        Calculer le score de pertinence entre deux textes.

        Score généralement compris entre 0 et 100.
        """

        query = self.normalize(query)
        choice = self.normalize(choice)

        if not query or not choice:
            return 0.0

        # Correspondance exacte : priorité absolue.
        if query == choice:
            return 100.0

        query_words = query.split()
        choice_words = choice.split()

        word_score, positions = self._matchWords(
            query_words,
            choice_words
        )

        matched_count = sum(
            position is not None
            for position in positions
        )

        # Éviter les résultats sans correspondance utile.
        if matched_count == 0:
            return 0.0

        coverage = matched_count / len(query_words)

        # La couverture est essentielle :
        # tous les mots recherchés doivent idéalement
        # être présents.
        score = word_score * 75
        score += coverage * 15

        # Bonus : la requête correspond au début du nom.
        if choice.startswith(query):
            score += 12

        # Bonus : mots dans le même ordre.
        valid_positions = [
            position
            for position in positions
            if position is not None
        ]

        if len(valid_positions) >= 2:

            if valid_positions == sorted(valid_positions):
                score += 5

            # Bonus supplémentaire pour les mots consécutifs.
            if all(
                b == a + 1
                for a, b in zip(
                    valid_positions,
                    valid_positions[1:]
                )
            ):
                score += 3

        # Bonus si le premier mot recherché correspond
        # au premier mot du nom.
        if positions and positions[0] == 0:
            score += 4

        # Pénalité pour les mots supplémentaires.
        extra_words = max(
            0,
            len(choice_words) - matched_count
        )

        score -= min(extra_words * 2.5, 15)

        # Pénalité si certains mots recherchés manquent.
        missing_words = len(query_words) - matched_count

        score -= missing_words * 15

        return max(0.0, min(score, 99.9))

    def fozySearch(self, query, limit=1000):
        """
        Retourner les termes indexés avec leur score.

        Format :
            [(terme, score, index), ...]
        """

        query = self.normalize(query)

        if not query or limit <= 0:
            return []

        results = []

        for idx, choice in enumerate(self.dict_index):

            score = self.searchScore(query, choice)

            if score > 0:
                results.append((choice, score, idx))

        results.sort(
            key=lambda item: item[1],
            reverse=True
        )

        return results[:limit]

    def search(
        self,
        search_text: str,
        limit=1000,
        min_score=25
    ):
        """
        Rechercher les résultats les plus pertinents.

        Args:
            search_text:
                Texte recherché.

            limit:
                Nombre maximal de résultats.

            min_score:
                Score minimal de pertinence.

        Returns:
            list[str] : noms des résultats classés.
        """

        query = self.normalize(search_text)

        if not query or limit <= 0:
            return []

        search_result = {}

        # Évaluer les noms complets et les synonymes.
        # Le découpage en mots est déjà pris en charge
        # par searchScore().
        for key, choice, words in self._entries:

            score = self.searchScore(query, choice)

            if score < min_score:
                continue

            if score > search_result.get(key, -1):
                search_result[key] = score

        # Trier par score, puis favoriser les noms courts
        # lorsque les scores sont identiques.
        results = sorted(
            search_result.items(),
            key=lambda item: (
                -item[1],
                len(self.normalize(item[0])),
                self.normalize(item[0])
            )
        )

        return [
            key
            for key, score in results[:limit]
        ]