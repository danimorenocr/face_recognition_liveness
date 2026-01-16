# FUNCIÓN calcular_score(resultados):
#     score = 0

#     SI rostro_detectado:
#         score += 0.3

#     SI stability:
#         score += 0.2

#     SI blink:
#         score += 0.3

#     SI motion:
#         score += 0.2

#     SI score >= 0.75:
#         isHuman = true
#     ELSE:
#         isHuman = false

#     RETURN isHuman, score
def calculate_score(blink, motion):
    score = 0.3  # rostro detectado
    if blink:
        score += 0.4
    if motion:
        score += 0.3

    return score >= 0.75, round(score, 2)
