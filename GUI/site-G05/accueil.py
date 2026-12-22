from pathlib import Path

import numpy as np
import pandas as pd
import streamlit as st
import streamlit.components.v1 as components

DOSSIER_APP = Path(__file__).resolve().parent

COURS = [
    ("h2", "1. Vaporisation"),
    ("p", "La vaporisation est le passage du liquide à la vapeur. L'ébullition commence quand la pression de vapeur égale la pression ambiante. Sous vide, la saumure bout à plus basse température."),
    ("li", ["Q = m(vap) × λ = U × A × ΔT", "Le sel dissous élève le point d'ébullition (EPE)", "Économie = eau évaporée / vapeur vive"]),
    ("h2", "2. Cristallisation"),
    ("p", "Formation d'un solide ordonné à partir d'une solution sursaturée : sursaturation, nucléation, puis croissance."),
    ("li", ["Sursaturation S = c / c*", "La solubilité de NaCl varie peu avec la température : on évapore", "La circulation forcée garde les cristaux en suspension"]),
    ("h2", "3. Exemple"),
    ("p", "F = 1000 kg/h à 10 %, sortie 25 % : L = 400 kg/h et V = 600 kg/h."),
]

CRISTAL = """<div id="c" style="height:420px"></div>
<script src="https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js"></script><script>
const T=THREE,el=document.getElementById('c'),W=el.clientWidth||320,s=new T.Scene(),cam=new T.PerspectiveCamera(45,W/420,.1,100),r=new T.WebGLRenderer({antialias:true,alpha:true});
r.setSize(W,420);el.appendChild(r.domElement);cam.position.z=13*Math.max(1,420/W);
const G=new T.Group();s.add(G);s.add(new T.HemisphereLight(0xffffff,0x1b4a6b,1));const l=new T.PointLight(0xffffff,1);l.position.set(6,6,8);s.add(l);
const M=c=>new T.MeshStandardMaterial({color:c,metalness:.4,roughness:.2});
for(let x=-1.5;x<=1.5;x++)for(let y=-1.5;y<=1.5;y++)for(let z=-1.5;z<=1.5;z++){const na=(x+y+z+4.5)%2;
 const a=new T.Mesh(new T.SphereGeometry(na?.3:.46,20,20),M(na?0xb388ff:0x5ee6a8));a.position.set(x*1.3,y*1.3,z*1.3);G.add(a)}
const boite=new T.BoxGeometry(5,5,5);G.add(new T.Mesh(boite,new T.MeshStandardMaterial({color:0xbfe8ff,transparent:true,opacity:.18,depthWrite:false})),new T.LineSegments(new T.EdgesGeometry(boite),new T.LineBasicMaterial({color:0x1b6ca8})));
const petits=[];for(let i=0;i<40;i++){const m=new T.Mesh(new T.BoxGeometry(.3,.3,.3),M(0xffffff));s.add(m);petits.push(m)}
(function f(t=0){requestAnimationFrame(f);const u=t/1000;G.rotation.set(u*.35,u*.5,0);
 petits.forEach((m,i)=>{const q=u*.4+i*.157,R=4.6+(i%3)*.5;m.position.set(R*Math.cos(q),Math.sin(q*3+i)*2,R*Math.sin(q));m.rotation.set(u+i,u,0)});r.render(s,cam)})();
</script>"""


def afficher_accueil(P, resoudre, pdf_bytes, aller):
    milieu, gauche, droite = st.container(), st.container(), st.container()
    with gauche:
        st.subheader("📚 Cours")
        st.write("Vaporisation et cristallisation.")
        st.download_button("📥 Cours en PDF (32 pages)", (DOSSIER_APP / "cours_NaCrys.pdf").read_bytes(), "cours_NaCrys.pdf", "application/pdf")
        st.button("Ouvrir le cours", on_click=aller, args=("cours",), key="a_cours")
    with milieu:
        st.subheader("Cristal de NaCl en 3D")
        if hasattr(st, "iframe"):
            st.iframe(CRISTAL, height=440)
        else:
            components.html(CRISTAL, height=440)
        st.caption("Réseau des ions Na⁺ (violet) et Cl⁻ (vert).")
    with droite:
        st.subheader("📈 Courbes de simulation")
        F = np.linspace(.5, 1.5, 11) * P.F
        try:
            res = [resoudre(type(P)(f, P.xF, P.xL, P.TF, P.T_vapeur, P.T_dernier, P.n_effets, P.epe)) for f in F]
            for titre, cle in (("Eau évaporée (kg/s)", "V_total_kg_s"), ("Vapeur vive (kg/s)", "vapeur_vive_kg_s")):
                st.caption(titre + " selon le débit F (kg/s)")
                st.line_chart(pd.DataFrame({"F": F, titre: [r[cle] for r in res]}), x="F", y=titre, height=150)
        except ValueError as e:
            st.warning(str(e))
        st.button("Toutes les simulations", on_click=aller, args=("logiciels",), key="a_sim")
