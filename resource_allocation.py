import numpy as np
import metrics

def professor_interest(score_matrix, profesores, materias, f1=1, f2=1):
    nom_materias = [m.name for m in materias]
    for i, prof in enumerate(profesores):
        for j, m in enumerate(prof.materias):
            if m in nom_materias:
                score_matrix[i][nom_materias.index(m)] += f1 * ((len(prof.materias) - j) / len(prof.materias))
        for m in prof.no_deseadas:
            if m in nom_materias:
                score_matrix[i][nom_materias.index(m)] -= f2
    return score_matrix


def professor_expertise(score_matrix, profesores, materias, f1=1):
    nom_materias = [m.name for m in materias]
    for i, prof in enumerate(profesores):
        max_area_score = max(prof.areas.values())
        if max_area_score==0:
            continue
        for area, expertise in prof.areas.items():
            for j, mat in enumerate(materias):
                if area in mat.areas:
                    score_matrix[i][j] += f1 * (expertise / (max_area_score * len(mat.areas)))
    return score_matrix


def asignar_cursos(score_matrix, profesores, materias):
    n_prof, n_mat = len(profesores), len(materias)
    score_transposed = score_matrix.T.copy()
    total_to_assign = sum(m.por_asignar for m in materias)
    total_horas = sum(m.por_asignar*m.horas for m in materias)
    max_per_prof = 1.25*(total_horas // n_prof)

    rng = np.random.default_rng()
    
    asignacion = [[] for _ in range(n_prof)]
    profesores_por_materia = [[] for _ in range(n_mat)]
    horas_prof = [0]*n_prof
    asignados = 0
    a = 0
    while total_to_assign - asignados > 0:
        if a == total_to_assign - asignados:
            max_per_prof = 1.1*max_per_prof
        a = total_to_assign - asignados
        #print(total_to_assign - asignados)
        #materias_idx = np.argsort(np.max(score_matrix,axis=0))[::-1]
        materias_idx=list(range(n_mat))
        rng.shuffle(materias_idx) 
        for idx_m in materias_idx:
            max_c = materias[idx_m].por_asignar - len(profesores_por_materia[idx_m])
            for idx_p in np.argsort(score_transposed[idx_m],kind='stable')[::-1]:
                if max_c == 0:
                    break
                horas_m = materias[idx_m].horas
                if horas_prof[idx_p]+ horas_m <= max_per_prof:
                    asignacion[idx_p].append(materias[idx_m])
                    horas_prof[idx_p] += horas_m
                    profesores_por_materia[idx_m].append(profesores[idx_p])
                    max_c -= 1
                    asignados += 1
    return asignacion, profesores_por_materia

    
class Profesor:
    __id_counter = 0

    def __init__(self, name, materias, no_deseadas, areas):
        self.id = Profesor.__id_counter
        Profesor.__id_counter += 1
        self.name = name
        self.materias = materias
        self.no_deseadas = no_deseadas
        self.areas = areas
        self.reset_asignacion()

    def set_cursos(self, cursos, keep=False):
        self.cursos = self.cursos + cursos if keep else cursos

    def set_horas(self):
        self.horas = sum(m.horas for m in self.cursos)

    def set_happiness(self):
        asignadas = [m.name for m in self.cursos]
        self.happiness = metrics.happiness(self.materias, self.no_deseadas, asignadas)

    def set_envy(self, envy_array):
        self.envy = envy_array
        self.total_envy = max(envy_array) if len(envy_array) > 1 else 0

    def set_wellness(self):
        self.wellness = self.happiness - self.total_envy

    def reset_asignacion(self):
        self.cursos = []
        self.horas = 0
        self.happiness = None
        self.envy = None
        self.total_envy = None
        self.wellness = None


class Materia:
    __id_counter = 0

    def __init__(self, name, areas, horas, cantidad):
        self.id = Materia.__id_counter
        Materia.__id_counter += 1
        self.name = name
        self.areas = areas
        self.horas = horas
        self.cantidad = cantidad
        self.reset_asignacion()

    def set_profesores(self, profesores, keep=False):
        self.profesores = self.profesores + profesores if keep else profesores

    def set_por_asignar(self):
        self.por_asignar = self.cantidad - len(self.profesores)

    def reset_asignacion(self):
        self.profesores = []
        self.por_asignar = self.cantidad


class Departamento:
    __id_counter = 0

    def __init__(self, name, profesores=None, materias=None):
        self.id = Departamento.__id_counter
        Departamento.__id_counter += 1
        self.name = name
        self.profesores = profesores or []
        self.materias = materias or []
        self.score_matrix = np.zeros((len(self.profesores), len(self.materias)))
        self.envy_matrix = np.zeros((len(self.profesores), len(self.profesores)))
        self.happiness = None
        self.envy = None
        self.wellness = None

    def data_profesores(self):
        return [
            [p.name, [m.name for m in p.cursos], p.horas, p.happiness, p.total_envy, p.wellness]
            for p in self.profesores
        ]

    def data_materias(self):
        return [
            [m.name, m.horas, m.cantidad, [p.name for p in m.profesores]]
            for m in self.materias
        ]

    def set_score_matrix(self, score_matrix):
        self.score_matrix = score_matrix

    def set_asignacion(self, asignacion, profes_materias, envy_mat):
        for i, prof in enumerate(self.profesores):
            prof.set_cursos(asignacion[i])
            prof.set_happiness()
            prof.set_horas()
            prof.set_envy(envy_mat[i])
            prof.set_wellness()
        for i, mat in enumerate(self.materias):
            mat.set_profesores(profes_materias[i])
            mat.set_por_asignar()
        self.envy_matrix = envy_mat
        self.set_metrics()

    def reset_asignacion(self):
        self.envy_matrix.fill(0)
        self.happiness = None
        self.envy = None
        self.wellness = None
        for mat in self.materias:
            mat.reset_asignacion()
        for prof in self.profesores:
            prof.reset_asignacion()
            
    def mejor_asignacion(self,n,envy_th):
        best_wellness = -float('inf')
        best_assignment = (None, None,None)
        n_profes = len(self.profesores)
        
        for i in range(n):
            asignaciones, prof_materias = asignar_cursos(self.score_matrix, self.profesores, self.materias)
            name_materias = [[m.name for m in asignaciones[i]] for i in range(n_profes)]
            horas = [sum(m.horas for m in asignaciones[i]) for i in range(n_profes)]
            
            happiness_all = [
                metrics.happiness(prof.materias, prof.no_deseadas, name_materias[i])
                for i, prof in enumerate(self.profesores)
            ]  
            
            envy_mat = metrics.envy_matrix(self.profesores, asignaciones, horas, self.score_matrix, self.materias)
            
            wellness_all = [
                happiness_all[i] - max(envy_mat[i])
                for i in range(n_profes)
            ]
            wellness_total = np.mean(wellness_all)
            
            if (wellness_total > best_wellness) and (np.max(envy_mat)<=envy_th):
                best_wellness = wellness_total
                best_assignment = (asignaciones, prof_materias,envy_mat.copy())
        if best_assignment != (None,None,None):
            self.set_asignacion(*best_assignment)

    
    def set_metrics(self):
        n = len(self.profesores)
        self.happiness = np.mean([p.happiness for p in self.profesores])
        self.envy = np.mean([p.total_envy for p in self.profesores])
        self.wellness = np.mean([p.wellness for p in self.profesores])