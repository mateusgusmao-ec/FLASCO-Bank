import atexit
from flask import Flask, render_template, request, redirect, url_for, flash
from agencia import Agencia
from analise import AnaliseFinanceira

app = Flask(__name__)

def formatar_moeda(valor):
    sinal = "-" if valor < 0 else ""
    texto = f"{abs(valor):,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
    return f"{sinal}R$ {texto}"

app.jinja_env.filters["moeda"] = formatar_moeda

app.secret_key = "flasco_bank_etapa5_poo"

agencia = Agencia.carregar_json("dados.json")
analise = AnaliseFinanceira(agencia)


def salvar_ao_encerrar():
    agencia.salvar_json("dados.json")


atexit.register(salvar_ao_encerrar)


@app.route("/")
def dashboard():
    dados_dashboard = analise.gerar_dashboard()
    return render_template("index.html", dados=dados_dashboard)


@app.route("/cadastrar_cliente", methods=["POST"])
def cadastrar_cliente_web():
    nome = request.form.get("nome")
    cpf = request.form.get("cpf")
    nascimento = request.form.get("nascimento")

    sucesso, mensagem = agencia.cadastrar_cliente(nome, cpf, nascimento)
    flash(mensagem, "sucesso" if sucesso else "erro")
    return redirect(url_for("dashboard"))


@app.route("/cadastrar_conta", methods=["POST"])
def cadastrar_conta_web():
    numero = request.form.get("numero")
    cpf = request.form.get("cpf")
    tipo = request.form.get("tipo")
    saldo_str = request.form.get("saldo", "0")

    try:
        saldo_inicial = float(saldo_str)
    except ValueError:
        saldo_inicial = 0.0

    sucesso, mensagem = agencia.cadastrar_conta(numero, cpf, tipo, saldo_inicial)
    flash(mensagem, "sucesso" if sucesso else "erro")
    return redirect(url_for("dashboard"))

@app.route("/excluir_conta/<numero>", methods=["POST"])
def excluir_conta_web(numero):
    sucesso, mensagem = agencia.excluir_conta(numero)
    if sucesso:
        agencia.salvar_json("dados.json")
    flash(mensagem, "sucesso" if sucesso else "erro")
    return redirect(url_for("dashboard"))


@app.route("/transacao", methods=["POST"])
def realizar_transacao_web():
    operacao = request.form.get("operacao")
    numero_origem = request.form.get("numero_origem")
    numero_destino = request.form.get("numero_destino")
    valor_str = request.form.get("valor", "0")

    try:
        valor = float(valor_str)
    except ValueError:
        valor = 0.0

    conta_origem = agencia.buscar_conta(numero_origem)
    if conta_origem is None:
        flash("Conta não encontrada.", "erro")
        return redirect(url_for("dashboard"))

    if operacao == "depositar":
        if conta_origem.depositar(valor):
            flash(f"Depósito de R$ {formatar_moeda(valor)} realizado na conta {conta_origem.numero}.", "sucesso")
        else:
            flash("Valor de depósito inválido.", "erro")

    elif operacao == "sacar":
        if conta_origem.sacar(valor):
            flash(f"Saque de R$ {formatar_moeda(valor)} realizado na conta {conta_origem.numero}.", "sucesso")
        else:
            flash("Saldo insuficiente ou valor inválido.", "erro")

    elif operacao == "transferir":
        conta_destino = agencia.buscar_conta(numero_destino)
        if conta_destino is None:
            flash("Conta de destino não encontrada.", "erro")
        elif conta_origem.numero == conta_destino.numero:
            flash("A conta de destino deve ser diferente da origem.", "erro")
        elif conta_origem.transferir(conta_destino, valor):
            flash(f"Transferência de R$ {formatar_moeda(valor)} realizada com sucesso.", "sucesso")
        else:
            flash("Saldo insuficiente para transferência.", "erro")

    return redirect(url_for("dashboard"))

@app.route("/extrato")
def extrato():
    numero = request.args.get("numero")
    conta = agencia.buscar_conta(numero)

    if conta is None:
        flash("Conta não encontrada.", "erro")
        return redirect(url_for("dashboard"))

    return render_template("extrato.html", conta=conta)

@app.route("/buscar")
def buscar():
    cpf = request.args.get("cpf", "").strip()
    numero = request.args.get("numero", "").strip()
    pesquisou = bool(cpf or numero)

    cliente = None
    contas = []
    erro = None

    if pesquisou:
        if cpf:
            cliente = agencia.buscar_cliente(cpf)

        if cpf and cliente is None:
            erro = "Nenhum cliente encontrado para este CPF."
        elif numero:
            conta = agencia.buscar_conta(numero)
            if conta is None:
                erro = "Nenhuma conta encontrada com este número."
            elif cliente is not None and conta.cliente.cpf != cliente.cpf:
                erro = "Esta conta não pertence ao CPF informado."
            else:
                cliente = conta.cliente
                contas = [conta]
        else:
            contas = cliente.contas

    return render_template(
        "buscar.html",
        cpf=cpf, numero=numero, pesquisou=pesquisou,
        cliente=cliente, contas=contas, erro=erro
    )


@app.route("/excluir_cliente/<cpf>", methods=["POST"])
def excluir_cliente_web(cpf):
    sucesso, mensagem = agencia.excluir_cliente(cpf)
    if sucesso:
        agencia.salvar_json("dados.json")
    flash(mensagem, "sucesso" if sucesso else "erro")
    return redirect(url_for("dashboard"))


if __name__ == "__main__":
    app.run(debug=True, use_reloader=False)
