import numpy as np


def happiness(pedidas,no_pedidas,asignadas):
    '''
    *Compara las materias pedidas y asignadas.
    *Mientras mayor sea el valor de la metrica indica que las
    materias pedidas fueron asignadas al profesor.
    *Si el valor es 1, indica que las n materias asignadas
    corresponden a las n primeras materias pedidas por el profesor.
    *Si el valor es -1, indica que de las n materias asiganadas
    ninguna fue pedida por el profesor.
    *Similar a la anterior pero hay una penalizacion por asignar
    materias no pedidas.
    '''
    r_happiness=0
    n = len(pedidas)
    a = len(asignadas)
    for m in asignadas:
        if m in pedidas:
            r_happiness += (n-pedidas.index(m))/(a*n)
        elif m in no_pedidas:
            r_happiness -= 1/a
    return r_happiness


    
def envy_by_materia(pedidas,asignadas,asignaciones):
    '''
    Si un profesor(A) quiere una materia asignada a otro profesor(B) se crea
    envidia en el profesor A.
    Si un profesor A pidio una materia y no se le asigno, este profesor
    incrementara la envia hacia los profesores a los que si se les fue asignada
    dicha materia.
    
    '''
    n_profes = len(asignaciones)
    env_arr = np.zeros(n_profes)
    score = len(pedidas)
    for mp in pedidas[:len(asignadas)]:
        if mp not in asignadas:
            for p in range(n_profes):
                if mp in asignaciones[p]:
                    env_arr[p] = score
            break
        score-=1
    return env_arr/len(pedidas)
                    
    
    
    
def envy_by_horas(horas,horas_asignadas):
    '''
    Si un profesor(A) tiene mas horas asignadas que otro profesor(B) se crea
    envidia en el profesor A.
    Si un profesor A tiene una mayor carga que otros profesores, este profesor
    incrementara la envia hacia los profesores que tengan menor carga academica.
    
    '''
    n_profes = len(horas_asignadas)
    env_arr = np.zeros(n_profes)
    diff = max(horas_asignadas)-min(horas_asignadas)
    if diff>0:
        for p in range(n_profes):
            diff_p = horas-horas_asignadas[p]
            if diff_p>0:
                env_arr[p]=diff_p/diff 
    return env_arr


def envy_by_asignaciones(pedidas,no_pedidas,asignadas,asignaciones):
    '''
    Se evalua las preferencias del profesor p sobre las asignaciones del profesor j.
    Es decir, se evalua que tan feliz seria el profesor p con las materias
    asignadas al profesor j.
    '''
    n_profes = len(asignaciones)
    env_arr = np.zeros(n_profes)
    for p in range(n_profes):
        env = happiness(pedidas,no_pedidas,asignaciones[p]) - happiness(pedidas,no_pedidas,asignadas)
        env_arr[p] = 0 if env<0 else env/2
    return env_arr
    

def envy(pedidas, no_pedidas, asignadas, horas_asignadas, asignaciones, horas):
    m1 = envy_by_materia(pedidas,asignadas,asignaciones)
    m2 = envy_by_horas(horas_asignadas,horas)
    m3 = envy_by_asignaciones(pedidas,no_pedidas,asignadas,asignaciones)
    envy_arr = m1+m2+m3
    return envy_arr


def envy_by_score(score_matrix,asignaciones,materias):
    n_profes = len(asignaciones)
    name_materias = [m.name for m in materias]
    envy_mat = np.zeros((n_profes,n_profes))
    for p in range(n_profes):
        for j in range(n_profes):
            for m in asignaciones[j]:
                envy_mat[p][j] += score_matrix[p][name_materias.index(m.name)]
    envy_mat = envy_mat/[len(asignaciones[j]) if len(asignaciones[j])>0 else 1 for j in range(n_profes)]
    envy_mat = envy_mat-np.array([np.diag(envy_mat)]).T
    envy_mat[envy_mat<0]=0
    mat_max = np.max(envy_mat) if np.max(envy_mat)!= 0 else 1
    envy_mat = envy_mat/mat_max
    return envy_mat



def envy_matrix(profesores, asignaciones, horas, score_matrix, materias):
    n_profes = len(profesores)
    name_materias = [[m.name for m in asignaciones[p]] for p in range(n_profes)]
    envy_mat = np.array([envy(
                    profesores[p].materias,
                    profesores[p].no_deseadas,
                    name_materias[p],
                    horas[p],
                    asignaciones,
                    horas
                )
                for p in range(n_profes)
            ])
    
    envy_mat = envy_mat + envy_by_score(score_matrix,asignaciones,materias)
    envy_mat = envy_mat/4
    return envy_mat

def wellness(pedidas,no_pedidas,asignadas,horas_asignadas,asignaciones,horas):
    h = happiness(pedidas,no_pedidas,asignadas)
    e = max(envy(pedidas,no_pedidas,asignadas,horas_asignadas,asignaciones,horas))
    wns = h-e
    return wns

