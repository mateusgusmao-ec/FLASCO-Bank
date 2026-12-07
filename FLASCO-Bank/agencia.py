
import json
from cliente import Cliente
from conta import ContaCorrente, ContaPoupanca


class Agencia:

    def __init__(self, numero="0001", nome="Agência Central FLASCO-Bank"):
        self.numero = str(numero)
        self.nome = nome
        self.clientes = []
        self.contas = []

    def buscar_cliente(self, cpf):
        cpf_limpo = Cliente.limpar_cpf(cpf)

        for cliente in self.clientes:
            if cliente.cpf == cpf_limpo:
                return cliente

        return None

    def cadastrar_cliente(self, nome, cpf, data_nascimento):
        cpf_limpo = Cliente.limpar_cpf(cpf)

        if not Cliente.validar_cpf(cpf_limpo):
            return False, "CPF inválido!"

        if self.buscar_cliente(cpf_limpo) is not None:
            return False, "CPF já cadastrado!"

        novo_cliente = Cliente(nome, cpf_limpo, data_nascimento)
        self.clientes.append(novo_cliente)

        return True, f"Cliente {novo_cliente.nome} cadastrado com sucesso!"

    def buscar_conta(self, numero):
        num_str = str(numero)

        for conta in self.contas:
            if conta.numero == num_str:
                return conta

        return None

    def buscar_contas_por_cpf(self, cpf):
        cliente = self.buscar_cliente(cpf)

        if cliente:
            return cliente.contas

        return []

    def cadastrar_conta(self, numero, cpf_cliente, tipo, saldo_inicial=0.0):
        if self.buscar_conta(numero) is not None:
            return False, "Já existe uma conta com este número."

        cliente = self.buscar_cliente(cpf_cliente)

        if cliente is None:
            return False, "Cliente não encontrado para o CPF informado."

        tipo_normalizado = tipo.lower().strip()
        saldo_valido = max(0.0, float(saldo_inicial))

        if tipo_normalizado == "corrente":
            nova_conta = ContaCorrente(numero, cliente, saldo_valido)

        elif tipo_normalizado == "poupanca":
            nova_conta = ContaPoupanca(numero, cliente, saldo_valido)

        else:
            return False, "Tipo inválido! Escolha apenas Corrente ou Poupança."

        if saldo_valido > 0:
            nova_conta._registrar("Saldo inicial", saldo_valido)
        
        self.contas.append(nova_conta)
        cliente.adicionar_conta(nova_conta)

        return True, f"Conta {nova_conta.tipo} {nova_conta.numero} criada com sucesso!"

    def excluir_cliente(self, cpf):
        cliente = self.buscar_cliente(cpf)

        if cliente is None:
            return False, "Cliente não encontrado."

        if any(conta.saldo > 0 for conta in cliente.contas):
            return False, "Não é possível excluir: o cliente ainda tem saldo em conta."

        for conta in list(cliente.contas):
            self.contas.remove(conta)

        self.clientes.remove(cliente)

        return True, f"Cliente {cliente.nome} excluído com sucesso!"

    def excluir_conta(self, numero):
        conta = self.buscar_conta(numero)

        if conta is None:
            return False, "Conta não encontrada."

        if conta.saldo > 0:
            return False, "Não é possível excluir: a conta ainda tem saldo."

        self.contas.remove(conta)
        conta.cliente.contas.remove(conta)

        return True, f"Conta {conta.numero} excluída com sucesso!"

    def salvar_json(self, caminho="dados.json"):
        estrutura = {
            "agencia": {
                "numero": self.numero,
                "nome": self.nome
            },
            "clientes": [c.to_dict() for c in self.clientes],
            "contas": [ct.to_dict() for ct in self.contas]
        }

        with open(caminho, "w", encoding="utf-8") as arquivo:
            json.dump(estrutura, arquivo, indent=4, ensure_ascii=False)

    @classmethod
    def carregar_json(cls, caminho="dados.json"):
        try:
            with open(caminho, "r", encoding="utf-8") as arquivo:
                dados = json.load(arquivo)

            # FORMATO ORIGINAL: LISTA DE AGÊNCIAS
            if isinstance(dados, list):

                if not dados:
                    return cls()

                info_agencia = dados[0]

                agencia = cls(
                    numero=info_agencia.get("numero", "0001"),
                    nome=info_agencia.get(
                        "nome", "Agência Central FLASCO-Bank"
                    )
                )

                for dados_agencia in dados:
                    for c_dict in dados_agencia.get("clientes", []):

                        cpf = Cliente.limpar_cpf(c_dict["cpf"])

                        if agencia.buscar_cliente(cpf) is not None:
                            continue

                        cliente = Cliente(
                            c_dict["nome"],
                            cpf,
                            c_dict.get("data_nascimento", "Não informado")
                        )

                        agencia.clientes.append(cliente)

                        for ct_dict in c_dict.get("contas", []):

                            tipo = ct_dict["tipo"].lower()

                            if tipo in ("contacorrente", "corrente"):
                                conta = ContaCorrente(
                                    ct_dict["numero"],
                                    cliente,
                                    ct_dict["saldo"]
                                )

                            elif tipo in ("contapoupanca", "poupanca"):
                                conta = ContaPoupanca(
                                    ct_dict["numero"],
                                    cliente,
                                    ct_dict["saldo"]
                                )

                            else:
                                continue

                            agencia.contas.append(conta)
                            cliente.adicionar_conta(conta)

                return agencia

           
            elif isinstance(dados, dict):

                info_agencia = dados.get("agencia", {})

                agencia = cls(
                    numero=info_agencia.get("numero", "0001"),
                    nome=info_agencia.get(
                        "nome", "Agência Central FLASCO-Bank"
                    )
                )

                for c_dict in dados.get("clientes", []):
                    cliente = Cliente.from_dict(c_dict)
                    agencia.clientes.append(cliente)

                for ct_dict in dados.get("contas", []):

                    cliente = agencia.buscar_cliente(
                        ct_dict["cpf_cliente"]
                    )

                    if cliente is None:
                        continue

                    tipo = ct_dict["tipo"]

                    if tipo == "corrente":
                        conta = ContaCorrente(
                            ct_dict["numero"],
                            cliente,
                            ct_dict["saldo"],
                            ct_dict.get("transacoes", [])
                        )

                    elif tipo == "poupanca":
                        conta = ContaPoupanca(
                            ct_dict["numero"],
                            cliente,
                            ct_dict["saldo"],
                            ct_dict.get("transacoes", [])
                        )

                    else:
                        continue

                    agencia.contas.append(conta)
                    cliente.adicionar_conta(conta)

                return agencia

            return cls()

        except (FileNotFoundError, json.JSONDecodeError, KeyError):
            return cls()
