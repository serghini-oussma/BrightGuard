"""
Lookup table pour les recommandations selon l'état du panneau
"""

RECOMMENDATIONS = {
    'bon': {
        'cout': 0,
        'perte_energie': 0,
        'urgence': 'basse',
        'conseil': 'Aucune action requise'
    },
    'clean': {
        'cout': 0,
        'perte_energie': 0,
        'urgence': 'basse',
        'conseil': 'Panneau propre et en bon état. Aucune action requise.'
    },
    'bird_drop': {
        'cout': 30,
        'perte_energie': 10,
        'urgence': 'basse',
        'conseil': 'Nettoyer le panneau avec de l\'eau et un chiffon doux pour enlever les fientes.'
    },
    'dusty': {
        'cout': 50,
        'perte_energie': 15,
        'urgence': 'moyenne',
        'conseil': 'Nettoyer le panneau avec un chiffon doux'
    },
    'electrical_damage': {
        'cout': 200,
        'perte_energie': 60,
        'urgence': 'haute',
        'conseil': 'Contacter un électricien certifié'
    },
    'physical_damage': {
        'cout': 400,
        'perte_energie': 80,
        'urgence': 'critique',
        'conseil': 'Remplacement immédiat nécessaire'
    },
    'snow_covered': {
        'cout': 10,
        'perte_energie': 100,
        'urgence': 'moyenne',
        'conseil': 'Déneiger délicatement'
    }
}


def get_recommendation(state):
    """
    Retourne les recommandations pour un état donné
    
    Args:
        state: 'bon', 'dusty', 'electrical_damage', 'physical_damage', 'snow_covered'
    
    Returns:
        Dict avec cout, perte_energie, urgence, conseil
    """
    state_normalized = state.lower()
    return RECOMMENDATIONS.get(state_normalized, RECOMMENDATIONS['bon'])
