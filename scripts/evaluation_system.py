from datetime import date

def split_field(field, sep='\n'):
    if isinstance(field, str):
        items = [item.strip() for item in field.replace(';', '\n').split('\n') if item.strip()]
        return items
    elif isinstance(field, dict):
        return list(field.values())
    elif isinstance(field, list):
        return field
    else:
        return []

def evaluate_proposal(proposal):
    # 1. Relevância Ambiental
    ind_env_raw = proposal.get('indicadores_ambientais', '')
    ind_env_list = split_field(ind_env_raw)
    count = len(ind_env_list)
    has_baseline = any('baseline' in str(v).lower() for v in ind_env_list)
    has_target = any('target' in str(v).lower() or 'meta' in str(v).lower() for v in ind_env_list)
    score_env = 0
    if not ind_env_list:
        motivo_env = 'Faltam indicadores ambientais claros.'
    else:
        score_env = min(30, 8 + 4*count + (10 if has_target else 0) + (8 if has_baseline else 0))
        motivo_env = f'Relevância ambiental: {score_env:.1f}/30'

    # 2. Viabilidade Técnica
    docs_raw = proposal.get('documentos', '')
    docs_list = split_field(docs_raw)
    metod = proposal.get('metodologia', '')
    tech_score = 0.0
    if len(docs_list) >= 3 and 'metodologia' in metod.lower():
        tech_score = 22
    elif len(docs_list) >= 2:
        tech_score = 14
    else:
        tech_score = 6
    motivo_tec = f'Viabilidade técnica: {tech_score:.1f}/25'

    # 3. Viabilidade Financeira
    try:
        valor = float(proposal.get('valor_solicitado', 0))
    except Exception:
        valor = 0.0
    try:
        dur = int(proposal.get('duracao_anos', 0))
    except Exception:
        dur = 1
    fin_score = 0.0
    if valor <= 0:
        motivo_fin = 'Orçamento inválido ou não informado.'
    else:
        per_year = valor / max(1, dur)
        if per_year < 200000:
            fin_score = 18
        elif per_year < 1000000:
            fin_score = 12
        else:
            fin_score = 6
    motivo_fin_det = f'Viabilidade financeira: {fin_score:.1f}/20'

    # 4. Uso de IA
    tech = proposal.get('uso_ia', False)
    ia_score = 12 if tech else 3
    motivo_ia = f'Uso de IA: {ia_score}/15'

    # 5. Participação Comunitária
    comunidade = proposal.get('participacao_comunitaria', False)
    comunidade_score = 8 if comunidade else 2
    motivo_com = f'Participação comunitária: {comunidade_score:.1f}/10'

    motivos = [motivo_env, motivo_tec, motivo_fin_det, motivo_ia, motivo_com]

    # Soma só os critérios válidos (se algum for texto explicativo, vira zero)
    def nota(m):
        try:
            return float(m.split(":")[1].split("/")[0].strip())
        except: return 0.0
    total_score = round(min(100, sum(nota(m) for m in motivos)), 2)

    # Recomendação
    if total_score < 40:
        recomendacao = 'Rever indicadores e detalhar metodologia; buscar parceiros técnicos.'
    elif total_score < 70:
        recomendacao = 'Melhorar plano financeiro e incluir monitoramento por IA e validação de campo.'
    else:
        recomendacao = 'Proposta sólida; avaliar co-financiamento e implementar plano.'

    return {
        'motivos': motivos,
        'pontuacao': total_score,
        'recomendacao': recomendacao,
        'data_avaliacao': date.today().isoformat()
    }
