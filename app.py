from flask import Flask, jsonify

app = Flask(__name__)


@app.route("/")
def home():
    return """
    <!DOCTYPE html>
    <html lang="pt-BR">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">

        <title>CostFlow</title>

        <style>
            * {
                box-sizing: border-box;
                margin: 0;
                padding: 0;
                font-family: Arial, sans-serif;
            }

            body {
                background: #f6f7f8;
                color: #1f2933;
            }

            .sidebar {
                position: fixed;
                left: 0;
                top: 0;
                width: 220px;
                height: 100vh;
                background: #ffffff;
                border-right: 1px solid #e5e7eb;
                padding: 28px 20px;
            }

            .logo {
                font-size: 24px;
                font-weight: 700;
                margin-bottom: 40px;
            }

            .menu-item {
                padding: 12px 14px;
                margin-bottom: 6px;
                border-radius: 8px;
                color: #5f6b76;
            }

            .menu-item.active {
                background: #eef2f4;
                color: #111827;
                font-weight: 600;
            }

            .main {
                margin-left: 220px;
                padding: 40px;
            }

            .header {
                margin-bottom: 35px;
            }

            .header h1 {
                font-size: 30px;
                margin-bottom: 8px;
            }

            .header p {
                color: #6b7280;
            }

            .cards {
                display: grid;
                grid-template-columns: repeat(4, 1fr);
                gap: 18px;
                margin-bottom: 35px;
            }

            .card {
                background: white;
                border: 1px solid #e5e7eb;
                border-radius: 12px;
                padding: 22px;
            }

            .card-title {
                font-size: 13px;
                color: #6b7280;
                margin-bottom: 12px;
            }

            .card-value {
                font-size: 28px;
                font-weight: 700;
            }

            .section {
                background: white;
                border: 1px solid #e5e7eb;
                border-radius: 12px;
                padding: 24px;
            }

            .section h2 {
                font-size: 18px;
                margin-bottom: 20px;
            }

            table {
                width: 100%;
                border-collapse: collapse;
            }

            th,
            td {
                padding: 14px;
                text-align: left;
                border-bottom: 1px solid #edf0f2;
            }

            th {
                color: #6b7280;
                font-size: 12px;
                font-weight: 600;
            }

            td {
                font-size: 14px;
            }

            .status {
                display: inline-block;
                padding: 6px 10px;
                border-radius: 20px;
                background: #eef2f4;
                font-size: 12px;
            }

            @media (max-width: 900px) {
                .cards {
                    grid-template-columns: repeat(2, 1fr);
                }
            }
        </style>
    </head>

    <body>

        <aside class="sidebar">

            <div class="logo">
                CostFlow
            </div>

            <div class="menu-item active">
                Home
            </div>

            <div class="menu-item">
                Importação
            </div>

            <div class="menu-item">
                Notas
            </div>

            <div class="menu-item">
                Delegação
            </div>

            <div class="menu-item">
                NPC
            </div>

            <div class="menu-item">
                EC
            </div>

            <div class="menu-item">
                Aprovação
            </div>

        </aside>


        <main class="main">

            <div class="header">

                <h1>
                    Visão Geral
                </h1>

                <p>
                    Acompanhamento geral do fluxo de custos.
                </p>

            </div>


            <div class="cards">

                <div class="card">
                    <div class="card-title">
                        Notas Ativas
                    </div>

                    <div class="card-value">
                        128
                    </div>
                </div>


                <div class="card">
                    <div class="card-title">
                        Aguardando Delegação
                    </div>

                    <div class="card-value">
                        34
                    </div>
                </div>


                <div class="card">
                    <div class="card-title">
                        Aguardando Aprovação
                    </div>

                    <div class="card-value">
                        18
                    </div>
                </div>


                <div class="card">
                    <div class="card-title">
                        Próximas do Vencimento
                    </div>

                    <div class="card-value">
                        12
                    </div>
                </div>

            </div>


            <div class="section">

                <h2>
                    Notas recentes
                </h2>

                <table>

                    <thead>
                        <tr>
                            <th>Nota</th>
                            <th>Terminal</th>
                            <th>Valor</th>
                            <th>Estágio</th>
                            <th>Vencimento</th>
                        </tr>
                    </thead>

                    <tbody>

                        <tr>
                            <td>548921</td>
                            <td>Itapoá</td>
                            <td>R$ 18.450,00</td>
                            <td>
                                <span class="status">
                                    Delegação
                                </span>
                            </td>
                            <td>22/08/2026</td>
                        </tr>

                        <tr>
                            <td>548922</td>
                            <td>DP World</td>
                            <td>R$ 42.100,00</td>
                            <td>
                                <span class="status">
                                    Aprovação
                                </span>
                            </td>
                            <td>25/08/2026</td>
                        </tr>

                        <tr>
                            <td>548923</td>
                            <td>Portonave</td>
                            <td>R$ 9.870,00</td>
                            <td>
                                <span class="status">
                                    Emitir OS
                                </span>
                            </td>
                            <td>28/08/2026</td>
                        </tr>

                    </tbody>

                </table>

            </div>

        </main>

    </body>
    </html>
    """


@app.route("/health")
def health():
    return jsonify(
        status="ok",
        service="cecostflow-web"
    ), 200


if __name__ == "__main__":
    app.run(
        host="0.0.0.0",
        port=8080
    )