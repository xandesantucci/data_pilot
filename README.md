# data_pilot

0. O Data_pilot é um programa que utiliza das ferramentas pandas, streamlit, e outras bibliotecas python, para gerar dashboard de resumo dos dados inseridos, tendo já um exemplo de vendas;
1. Dados preparados, fazendo as limpezas necessárias e salvando o arquivo limpo;
2. Métricas feitas receita, pedidos, ticket médio, clientes únicos e taxa de cancelamento;
3. Painel montado e mostrando principais métricas;
4. Separei o streamlit em páginas e a do Chat ficou em uma separada, onde as perguntas foram testadas, a pergunta de "resuma os dados" entrega um panorama geral dos dados;
5. Ferramentas de interação com o chat criadas e testadas;
6. Evoluções:
  a. Coloquei os filtros sendo mais abrangentes que o Expert, assim como tudo nas páginas sendo alteradas por eles. No exemplo o chat olhava a base toda sempre, mas com os filtros, ele acaba sendo mais preciso e usando menos tokens;
  b. Coloquei um botão de subir outra base, assim como um de refresh da parte de limpeza;
  c. Criei novas métricas e novos cards do st.metrics para retornar os meses de melhor e pior performance no espaço de tempo;
  d. Elaborei melhor os gráficos me trazendo a média pelos grupos de classificação.
   
