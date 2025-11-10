import streamlit as st
import openai
from fpdf import FPDF
import io

st.set_page_config(page_title="Prontuário Médico com IA", layout="wide")

st.title("🩺 Prontuário Médico com Inteligência Artificial")

st.markdown("""
Este aplicativo converte **áudios de consultas médicas** em **prontuários clínicos estruturados** automaticamente, utilizando a API da OpenAI.
""")

# Configuração da chave da API
openai.api_key = st.secrets["OPENAI_API_KEY"]

# Identificação do paciente
st.header("🧍 Identificação do Paciente")
nome = st.text_input("Nome do paciente:")
idade = st.number_input("Idade:", min_value=0, max_value=120)
sexo = st.selectbox("Sexo:", ["Masculino", "Feminino", "Outro"])
data_consulta = st.date_input("Data da consulta:")

st.divider()

# Upload do áudio
st.header("🎤 Áudio da consulta")
audio_file = st.file_uploader("Envie o áudio da consulta (formato MP3, WAV ou M4A)", type=["mp3", "wav", "m4a"])

if audio_file is not None:
    st.audio(audio_file)
    with st.spinner("Transcrevendo áudio..."):
        transcript = openai.audio.transcriptions.create(
            model="gpt-4o-mini-transcribe",
            file=audio_file
        )
        texto_transcrito = transcript.text
    st.success("Transcrição concluída!")
    st.text_area("📝 Texto transcrito:", texto_transcrito, height=200)

    st.divider()
    st.header("🤖 Gerar prontuário com IA")

    if st.button("Gerar prontuário"):
        with st.spinner("Gerando prontuário..."):
            prompt = f"""
            Você é um assistente médico. A partir da transcrição da consulta abaixo, gere um prontuário estruturado com os seguintes campos:

            - Identificação do paciente
            - Queixa principal
            - História da doença atual (HDA)
            - Antecedentes pessoais e familiares
            - Exame físico
            - Hipóteses diagnósticas
            - Conduta / Plano terapêutico

            Transcrição da consulta:
            {texto_transcrito}
            """
            resposta = openai.chat.completions.create(
                model="gpt-4o-mini",
                messages=[{"role": "user", "content": prompt}]
            )
            prontuario = resposta.choices[0].message.content

        st.success("✅ Prontuário gerado com sucesso!")
        st.text_area("📄 Prontuário completo:", prontuario, height=400)

        # Gerar PDF
        pdf = FPDF()
        pdf.add_page()
        pdf.set_font("Arial", size=12)
        pdf.multi_cell(0, 10, f"Prontuário Médico\n\nNome: {nome}\nIdade: {idade}\nSexo: {sexo}\nData: {data_consulta}\n\n{prontuario}")
        pdf_buffer = io.BytesIO(pdf.output(dest='S').encode('latin1'))

        st.download_button(
            label="📥 Baixar prontuário em PDF",
            data=pdf_buffer,
            file_name=f"prontuario_{nome}.pdf",
            mime="application/pdf"
        )
