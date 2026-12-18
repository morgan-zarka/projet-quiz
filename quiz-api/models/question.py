from dataclasses import dataclass


@dataclass
class Question:
    position: int
    title: str
    text: str
    image: str | None
    possible_answers: list[dict]
    id: int | None = None

    @classmethod
    def from_json(cls, question_data):
        if not isinstance(question_data, dict):
            raise ValueError("Payload JSON invalide")

        position = question_data.get("position")
        if isinstance(position, bool) or not isinstance(position, int) or position < 1:
            raise ValueError("Le champ 'position' doit être un entier >= 1")

        for field in ("title", "text"):
            if not isinstance(question_data.get(field), str) or not question_data[field].strip():
                raise ValueError(f"Le champ '{field}' est requis")

        possible_answers = question_data.get("possibleAnswers")
        if not isinstance(possible_answers, list) or not possible_answers:
            raise ValueError("Le champ 'possibleAnswers' doit être une liste non vide")

        for answer in possible_answers:
            if (
                not isinstance(answer, dict)
                or not isinstance(answer.get("text"), str)
                or not answer["text"].strip()
                or not isinstance(answer.get("isCorrect"), bool)
            ):
                raise ValueError("Chaque réponse doit contenir un texte et un booléen 'isCorrect'")

        if sum(answer["isCorrect"] for answer in possible_answers) != 1:
            raise ValueError("Une question doit avoir exactement une bonne réponse")

        image = question_data.get("image")
        if image is not None and not isinstance(image, str):
            raise ValueError("Le champ 'image' doit être une chaîne ou null")

        return cls(
            position=position,
            title=question_data["title"],
            text=question_data["text"],
            image=image,
            possible_answers=possible_answers,
            id=question_data.get("id"),
        )

    def to_json(self):
        return {
            "id": self.id,
            "position": self.position,
            "title": self.title,
            "text": self.text,
            "image": self.image,
            "possibleAnswers": self.possible_answers,
        }
