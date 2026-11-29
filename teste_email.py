import smtplib
import ssl
import sys
import getpass

print("Python:", sys.version)
print("SSL:", ssl.OPENSSL_VERSION)
def _debug_seguro(self, *args):
    texto = " ".join(str(a) for a in args)
    if texto.startswith("send:"):
        return
    print("   [servidor]", texto)
smtplib.SMTP._print_debug = _debug_seguro
remetente = input("Gmail que envia: ").strip()
senha = getpass.getpass("Senha de app (não aparece ao digitar): ").replace(" ", "")
destino = input("Enviar para (Enter = você mesmo): ").strip() or remetente
print(f"\n(Tamanho da senha digitada: {len(senha)} caracteres. Deve ser 16.)")
def tentar(porta):
    print(f"\n=== Porta {porta} ===")
    etapa = "conectar"
    try:
        if porta == 465:
            s = smtplib.SMTP_SSL("smtp.gmail.com", 465, timeout=15,
                                 context=ssl.create_default_context())
        else:
            s = smtplib.SMTP("smtp.gmail.com", 587, timeout=15)
        s.set_debuglevel(1)
        print("1) conectou: OK")

        etapa = "ehlo"
        s.ehlo()
        print("2) ehlo: OK")

        if porta == 587:
            etapa = "starttls"
            s.starttls(context=ssl.create_default_context())
            s.ehlo()
            print("3) starttls: OK")

        etapa = "login"
        s.login(remetente, senha)
        print("4) login: OK")

        etapa = "enviar"
        texto = f"Subject: Teste System Monitor\nFrom: {remetente}\nTo: {destino}\n\nTeste ok."
        s.sendmail(remetente, [destino], texto.encode("utf-8"))
        print("5) enviado: OK")
        s.quit()
        return True
    except Exception as erro:
        print(f"FALHOU na etapa '{etapa}': {type(erro).__name__}: {erro}")
        return False


for porta in (587, 465):
    if tentar(porta):
        break
