# the squares that get the close layer
import pickle
def cells(): 
    C,V=pickle.load(open('/home/user/geo/ft/count.pkl','rb')); from city import S as S0
    return set(S0)|{k for k in C if C[k]>=800}
