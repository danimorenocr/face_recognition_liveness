def temporal_variation(prev, current):
    """
    Verifica que hay cambios entre frames (bloquea imagen congelada o replay).
    
    Args:
        prev: landmarks del frame anterior
        current: landmarks del frame actual
        
    Returns:
        bool: True si hay variación temporal suficiente
    """
    if not prev:
        return True

    total = 0
    for i in range(0, 468, 20):
        total += abs(prev[i]["x"] - current[i]["x"])

    return total > 0.01
