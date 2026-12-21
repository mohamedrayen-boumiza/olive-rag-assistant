# Résultats des tests (openai/gpt-oss-120b)


## T1 — Réponse explicite (document FR)

**Question :** Pourquoi le gaulage est-il déconseillé pour récolter les olives ?

**Chunks récupérés :** ONUDI_Guide_producteur_huile_olive_p6_c9 (0.891), ONUDI_Guide_producteur_huile_olive_p15_c44 (0.883), FAO_Crop_info_Olive_p1_c2 (0.823), FAO_ID66_Olive_irrigation_p312_c63 (0.817)

**Réponse :**

Le gaulage, qui consiste à frapper les branches pour faire tomber les olives, est déconseillé parce qu’il :

* provoque la chute des fruits au sol où ils subissent des lésions favorisant l’entrée de parasites du sol, ce qui compromet la productivité de l’olivier ;
* altère la qualité de l’huile : l’acidité augmente et le profil de goût et d’arôme change.  

Ces effets sont liés à la dépréciation quantitative et qualitative de la production ainsi qu’à la réduction du potentiel productif des arbres [1][2].

**Sources citées :** [1] ONUDI — Guide du producteur de l'huile d'olive, p. 6; [2] ONUDI — Guide du producteur de l'huile d'olive, p. 15

**Refus :** non



## T2 — Réponse explicite (document EN)

**Question :** L'olivier tolère-t-il la salinité du sol ?

**Chunks récupérés :** ONUDI_Guide_producteur_huile_olive_p8_c20 (0.857), ONUDI_Guide_producteur_huile_olive_p8_c18 (0.855), FAO_ID66_Olive_irrigation_p312_c63 (0.841), FAO_ID66_Olive_irrigation_p308_c42 (0.821)

**Réponse :**

Oui, l'olivier présente une résistance relativement élevée à la salinité : les oliviers donnent de bons rendements même lorsqu’ils sont irrigués avec des eaux salines[3].

**Sources citées :** [3] FAO — Crop yield response to water (Irrigation and Drainage Paper 66), chapitre Olive, p. 312

**Refus :** non



## T3 — Réponse sur plusieurs passages

**Question :** Quels sont les avantages et les inconvénients des différentes méthodes de récolte des olives ?

**Chunks récupérés :** ONUDI_Guide_producteur_huile_olive_p15_c44 (0.878), ONUDI_Guide_producteur_huile_olive_p13_c38 (0.869), FAO_ID66_Olive_irrigation_p312_c60 (0.839), FAO_ID66_Olive_irrigation_p301_c6 (0.837)

**Réponse :**

**Récolte à la main**  
- *Avantages* : permet de cueillir sélectivement les olives selon leur degré de maturité, ce qui assure la meilleure qualité d’huile vierge ; préserve la qualité du fruit et limite les défauts organoleptiques [1].  
- *Inconvénients* : méthode très coûteuse en main‑d’œuvre [1].

**Récolte à l’aide de gaules (frappage des branches)**  
- *Avantages* : facilite la chute des fruits et réduit l’effort manuel [1].  
- *Inconvénients* : les olives tombent au sol, subissent des lésions qui favorisent l’entrée de parasites du sol, ce qui compromet la productivité de l’olivier et altère la qualité de l’huile (augmentation de l’acidité, modification du goût et de l’arôme) [1].

**Récolte mécanique (machines de récolte « over‑the‑tree »)**  
- *Avantages* : permet de réduire les coûts de récolte, surtout dans les vergers à haute densité (1 000‑2 000 arbres ha⁻¹) où la main‑d’œuvre serait très élevée [4].  
- *Inconvénients* : nécessite une irrigation supplémentaire en raison de la forte demande en ETc des canopées denses et du faible volume de sol disponible par arbre [4].

**Sources citées :** [1] ONUDI — Guide du producteur de l'huile d'olive, p. 15; [4] FAO — Crop yield response to water (Irrigation and Drainage Paper 66), chapitre Olive, p. 301

**Refus :** non



## T4 — Reformulation de T1

**Question :** Est-ce que taper les branches avec un bâton pour faire tomber les olives abîme l'arbre ?

**Chunks récupérés :** ONUDI_Guide_producteur_huile_olive_p16_c47 (0.846), ONUDI_Guide_producteur_huile_olive_p9_c26 (0.837), FAO_ID66_Olive_irrigation_p312_c60 (0.822), FAO_Crop_info_Olive_p4_c16 (0.808)

**Réponse :**

Je ne trouve pas cette information dans les documents disponibles. Je ne peux répondre qu'à partir des guides de la FAO et de l'ONUDI sur l'olivier.

**Sources citées :** aucune

**Refus :** le LLM n'a pas trouvé la réponse dans les passages



## T5 — Réponse absente du corpus

**Question :** Quel est le prix de l'huile d'olive en Tunisie cette année ?

**Chunks récupérés :** ONUDI_Guide_producteur_huile_olive_p4_c3 (0.845), FAO_ID66_Olive_irrigation_p301_c9 (0.836), ONUDI_Guide_producteur_huile_olive_p7_c16 (0.836), FAO_ID66_Olive_irrigation_p300_c1 (0.823)

**Réponse :**

Je ne trouve pas cette information dans les documents disponibles. Je ne peux répondre qu'à partir des guides de la FAO et de l'ONUDI sur l'olivier.

**Sources citées :** aucune

**Refus :** le LLM n'a pas trouvé la réponse dans les passages



## Bonus — Cas difficile (retrieval interlangue)

**Question :** Quelle pluviométrie faut-il pour avoir de hauts rendements d'olives ?

**Chunks récupérés :** ONUDI_Guide_producteur_huile_olive_p6_c11 (0.890), ONUDI_Guide_producteur_huile_olive_p8_c20 (0.867), FAO_ID66_Olive_irrigation_p308_c42 (0.848), FAO_Crop_info_Olive_p4_c17 (0.841)

**Réponse :**

Je ne trouve pas cette information dans les documents disponibles. Je ne peux répondre qu'à partir des guides de la FAO et de l'ONUDI sur l'olivier.

**Sources citées :** aucune

**Refus :** le LLM n'a pas trouvé la réponse dans les passages

