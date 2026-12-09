
def evaluate_presentation(slides):
    slide_feedback = []
    total_score = 0
    seen_titles = set()

    for slide in slides:
        slide_number = slide.get("slide_number", 0)
        title = (slide.get("title") or "").strip()
        content = (slide.get("text") or "").strip()

        issues = []
        suggestions = []
        score = 100

        words = content.split()
        word_count = len(words)

        # Check for missing title
        if not title:
            issues.append("Slide has no title.")
            suggestions.append("Add a clear and meaningful title.")
            score -= 15

        # Check for empty slide
        if not content:
            issues.append("Slide has no body content.")
            suggestions.append("Add relevant content to this slide.")
            score -= 30

        # Check for very little content
        elif word_count < 5:
            issues.append("Slide contains very little text.")
            suggestions.append("Add more useful supporting information.")
            score -= 10

        # Check for excessive text
        if word_count > 120:
            issues.append("Slide contains too much text.")
            suggestions.append(
                "Reduce text and use concise bullet points."
            )
            score -= 15

        # Check for long sentences
        sentences = [
            sentence.strip()
            for sentence in content.split(".")
            if sentence.strip()
        ]

        for sentence in sentences:
            if len(sentence.split()) > 30:
                issues.append("Slide contains a very long sentence.")
                suggestions.append(
                    "Break long sentences into shorter statements."
                )
                score -= 5
                break

        # Check excessive uppercase text
        letters = [char for char in content if char.isalpha()]

        if letters:
            uppercase_ratio = (
                sum(char.isupper() for char in letters) / len(letters)
            )

            if uppercase_ratio > 0.70:
                issues.append("Excessive uppercase text detected.")
                suggestions.append(
                    "Use normal sentence case for better readability."
                )
                score -= 10

        # Check duplicate titles
        normalized_title = title.lower()

        if normalized_title and normalized_title in seen_titles:
            issues.append("Duplicate slide title detected.")
            suggestions.append(
                "Use a unique title for each slide."
            )
            score -= 10

        if normalized_title:
            seen_titles.add(normalized_title)

        score = max(0, min(100, score))
        total_score += score

        slide_feedback.append({
            "slide_number": slide_number,
            "score": score,
            "issues": issues,
            "suggestions": suggestions
        })

    overall_score = (
        round(total_score / len(slides))
        if slides else 0
    )

    if overall_score >= 85:
        summary = "The presentation has a strong text structure."
    elif overall_score >= 65:
        summary = "The presentation is good but needs some improvements."
    else:
        summary = "The presentation needs significant improvements."

    improvements = []

    if overall_score < 100:
        improvements.append(
            "Review slide-level feedback and address the identified issues."
        )

    return {
        "evaluation_mode": "rule_based",
        "overall_score": overall_score,
        "summary": summary,
        "slide_feedback": slide_feedback,
        "improvements": improvements
    }
