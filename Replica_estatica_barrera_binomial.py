
import math

import numpy as np
import matplotlib.pyplot as plt

#Alumna: Julieta Yasmín Gimenez
# tengo variables que representan muchas cosas asi que las voy a poner aca
# r = tasa libre de riesgo, sigma es la volatibilidad del activo o subyacente, T es madurez, N son los pasos del árbol


#funcion para hacer una call

def call_binomial_eu(S0, K, r, sigma, N, T):
    #tiempo dividido los pasos del árbol
    dt = T/N

    # el u tipico de clase y el d con los cuales llego a Su y Sd en las ramas delárbol
    u = math.exp(sigma * (dt**(1/2)))
    d = 1.0/u
    #saco la prob p
    p = (math.exp(r*dt)-d)/ (u-d)
    #descuento para pasar de un valor en el futuro a el valor hoy en un paso del árbol
    descuento_para_pasar_rama = math.exp(-r*dt)

    #lista de S(T)
    S_T = []
    for j in range(N+1):
        precio = S0 *(u**j)*(d**(N - j))
        S_T.append(precio)
    #calculo payoffs
    payoff=S_T
    for j in range(N+1):
        payoff[j] = max(S_T[j] - K, 0.0)
    #calculo el neuvo payoff teniendo en cuenta el descuento de pasar de rama y las probabilidades p y q
    for i in range(N-1, -1, -1):
        nuevos_payoffs = []
        for j in range(len(payoff)-1):
            valor = descuento_para_pasar_rama* (p * payoff[j+1]+ (1-p)*payoff[j])
            nuevos_payoffs.append(valor)
        payoff = nuevos_payoffs
    return float(payoff[0])

#La funcion down and out 
def bin_down_and_out_call(S0, K, B, r, sigma, T, N):
    #tiempo dividido los pasos del árbol
    dt = T/N
    # el u tipico de clase y el d con los cuales llego a Su y Sd en las ramas delárbol
    u = math.exp(sigma *(dt**(1/2)))

    d = 1.0/u
    #saco la prob p
    p = (math.exp(r*dt)-d)/(u-d)
    #descuento para pasar de un valor en el futuro a el valor hoy en un paso del árbol
    descuento_para_pasar_rama = math.exp(-r * dt)
    #lista de S(T)
    S_T = []
    for j in range(N+1):
        precio = S0 *(u**j)*(d **(N-j))
        S_T.append(precio)
    #Lista de Vi
    lista_V = []
    for s in S_T:
        if (s>B):

            valor =s-K
            if (valor<0):
                valor =0
                
            lista_V.append(valor)
        else:
            lista_V.append(0)


    #aca voy calculando los valores de la opcion de adelante para atras en el 
    # árbol binomial, por eso empiezo en N-1
    for i in range(N-1, -1, -1):
        V_sig = np.zeros(i+1)
        for j in range(i+1):

            S_del_nodo = S0 * (u**j) * (d**(i-j))
            if (S_del_nodo<=B ):
                V_sig[j] =0
            else:
                V_sig[j] = descuento_para_pasar_rama*(p *lista_V[j+1]+(1-p) *lista_V[j])
        lista_V = V_sig

    return float(lista_V[0])

##esta funcion es usando el metodo de reflexion
def replicacion_estatica(S0, K, B,r, sigma, T, N):

    mu = (r - 0.5 * sigma**2) / (sigma**2)
    call1 = call_binomial_eu(S0, K, r, sigma,N, T)
    #Precio reflejado
    S_reflejado = (B**2)/ S0
    call2 = call_binomial_eu(S_reflejado,K,r, sigma, N, T )
    #peso que ajusta cuánto de la call reflejada hay que restar
    peso =(B/S0)**(2 *mu)

    Valor_final_replica =call1 - peso*call2


    return Valor_final_replica

#-------------------------------Graficos ----------------------
#Parametros para usar de ejemplo para los graficos
s0 = 100
k = 100
r = 0.05
sigma = 0.2
T = 1
N = 200

#Graficos comparando con la barrera 
print("Barrera")


barreras = [60,65,70,75,80,85,90,95, 100]
valores_reales = []
valores_replicados = []
for B in barreras:
    precio_real =bin_down_and_out_call(s0,k,B,r,sigma,T,N)
    replica =replicacion_estatica(s0,k,B,r,sigma,T,N)
    valores_reales.append(precio_real)
    valores_replicados.append(replica)
    #print("Barrera", B, "->  exacto:", precio_real, " replica:", replica)

plt.plot(barreras, valores_reales, 'bo-', label='Real/Binomial')
plt.plot(barreras, valores_replicados, 'r--', label='Replica estatica')


plt.xlabel('Barrera B')
plt.ylabel('precio de la opcion')
plt.title('Comparacion con distintas barreras')
plt.legend()
plt.show()


# grafico segun la volatilidad
valores_reales = []
valores_replicados = []
sigmas = [0.1,0.15,0.2,0.25,0.3, 0.35, 0.4, 0.45, 0.5]
B = 80


print("Volatilidad")
for sigma in sigmas:
    precio_real = bin_down_and_out_call(s0, k, B, r, sigma, T, N)
    replica = replicacion_estatica(s0, k, B, r, sigma, T, N)
    valores_reales.append(precio_real)
    valores_replicados.append(replica)
    #print("sigma", sigma, "-> exacto:", precio_real, "  replica:", replica)

plt.plot(sigmas, valores_reales, 'bo-', label='Real/Binomial')
plt.plot(sigmas, valores_replicados, 'r--', label='Replica estatica')

plt.xlabel('Volatilidad (sigma)')
plt.ylabel('valor de la opcion')
plt.title('Comparacion segun la volatilidad')
plt.legend()
plt.show()
