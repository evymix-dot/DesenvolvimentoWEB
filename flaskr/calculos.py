from flask import Blueprint, flash, render_template, request

bp = Blueprint("calculos", __name__, url_prefix="/calculos")


def calcular_irpf_estimado(salario_bruto: float) -> dict:
    """
    Cálculo simplificado de IRPF para fins didáticos / estimativa rápida.
    Faixas ilustrativas aplicadas sobre o salário bruto informado.
    """
    if salario_bruto <= 2259.20:
        aliquota = 0.0
        parcela_deduzir = 0.0
    elif salario_bruto <= 2826.65:
        aliquota = 0.075
        parcela_deduzir = 169.44
    elif salario_bruto <= 3751.05:
        aliquota = 0.15
        parcela_deduzir = 381.44
    elif salario_bruto <= 4664.68:
        aliquota = 0.225
        parcela_deduzir = 662.77
    else:
        aliquota = 0.275
        parcela_deduzir = 896.00

    desconto = max(0.0, (salario_bruto * aliquota) - parcela_deduzir)
    salario_apos_ir = salario_bruto - desconto

    return {
        "salario_bruto": round(salario_bruto, 2),
        "aliquota_pct": aliquota * 100,
        "desconto": round(desconto, 2),
        "salario_apos_ir": round(salario_apos_ir, 2),
    }


def calcular_decimo_terceiro_rescisao(salario_base: float, meses_trabalhados: int) -> dict:
    """
    Calcula o 13º salário proporcional aproximado (avos de 1/12).
    """
    valor_proporcional = (salario_base / 12.0) * meses_trabalhados
    return {
        "salario_base": round(salario_base, 2),
        "meses_trabalhados": meses_trabalhados,
        "valor_proporcional": round(valor_proporcional, 2),
    }


@bp.route("/painel", methods=("GET", "POST"))
def painel():
    resultado_irpf = None
    resultado_rescisao = None

    if request.method == "POST":
        tipo_calc = request.form.get("tipo_calculo")

        if tipo_calc == "irpf":
            try:
                salario_bruto = float(request.form.get("salario_bruto", "").replace(",", "."))
                if salario_bruto < 0:
                    flash("Informe um salário bruto maior ou igual a zero.", "warning")
                else:
                    resultado_irpf = calcular_irpf_estimado(salario_bruto)
            except ValueError:
                flash("Valor de salário bruto inválido.", "danger")

        elif tipo_calc == "rescisao":
            try:
                salario_base = float(request.form.get("salario_base", "").replace(",", "."))
                meses = int(request.form.get("meses_trabalhados", "0"))
                if salario_base < 0 or not (1 <= meses <= 12):
                    flash("Informe um salário válido e meses entre 1 e 12.", "warning")
                else:
                    resultado_rescisao = calcular_decimo_terceiro_rescisao(salario_base, meses)
            except ValueError:
                flash("Preencha salário base e meses trabalhados corretamente.", "danger")

    return render_template(
        "calculos/index.html",
        resultado_irpf=resultado_irpf,
        resultado_rescisao=resultado_rescisao,
    )