\# Partie 5 — Mesures PostgreSQL : index et EXPLAIN ANALYZE



\## 1. Recherche exacte d'un titre



Requête testée :



```sql

EXPLAIN ANALYZE

SELECT \*

FROM items

WHERE titre = 'Item de test 123456';

```



| Mesure | Type de nœud | Temps d'exécution |

|---|---|---:|

| Avant création de l'index | `Seq Scan on items` | 33,020 ms |

| Après création de l'index | `Index Scan` | 0,143 ms |



\*\*Facteur d'accélération :\*\*



33,020 / 0,143 ≈ \*\*230,9 fois\*\*



\*\*Explication :\*\* sans index, PostgreSQL parcourt séquentiellement la table pour trouver le titre recherché. Avec l'index B-tree sur `titre`, il accède directement aux lignes correspondantes, ce qui réduit fortement le temps d'exécution.



\## 2. Cas (a) — Recherche avec un joker en début de chaîne



Requête testée :



```sql

EXPLAIN ANALYZE

SELECT \*

FROM items

WHERE titre LIKE '%123456';

```



\- Type de nœud : `Seq Scan` (à confirmer dans le résultat complet).

\- Temps d'exécution : \*\*43,238 ms\*\*.



\*\*Explication :\*\* le joker `%` placé au début ne permet généralement pas à l'index B-tree classique sur `titre` de localiser efficacement les correspondances. PostgreSQL doit donc parcourir la table.



\## 3. Cas (b) — Index sur la colonne `disponible`



Après création de l'index sur `disponible` et mise à jour des statistiques, les résultats sont les suivants.



| Filtre | Type de nœud | Temps d'exécution |

|---|---|---:|

| `disponible = TRUE` | `Seq Scan` | 34,268 ms |

| `disponible = FALSE` | `Index Scan` | 0,109 ms |



Le comptage des lignes donne :



| Disponibilité | Nombre d'items |

|---|---:|

| `TRUE` | 200 004 |

| `FALSE` | 0 |



\*\*Explication :\*\* tous les items sont disponibles. Pour `TRUE`, l'index est peu sélectif puisque toutes les lignes correspondent ; un parcours séquentiel est donc plus adapté. Pour `FALSE`, aucune ligne ne correspond : l'index permet de constater rapidement l'absence de résultat, sans parcourir toute la table.





\## Conclusion



Dans cette expérience, l'index sur `titre` a fait passer le temps de recherche exacte de 33,020 ms à 0,143 ms, soit une accélération mesurée d'environ \*\*231 fois\*\*. Toutefois, un index n'améliore pas systématiquement toutes les requêtes : son efficacité dépend notamment du type de recherche et de la proportion de lignes correspondantes.



