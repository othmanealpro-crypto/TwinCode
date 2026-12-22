# Le rapport d'architecture

`twincode archi <projet>` (et l'onglet **Rapport** de `twincode serve`) décrit un projet en cinq couches,
avec les liaisons entre elles :

| Couche | Ce qu'on y trouve |
|---|---|
| **Interface** | Écrans, pages, composants, widgets |
| **API** | Contrôleurs, routeurs, vues, fonctions edge, avec leurs routes (`GET /api/orders/{id}`) |
| **Services** | Logique métier, clients HTTP, hooks |
| **Accès aux données** | Entités, modèles, dépôts (repositories), DAO, schémas |
| **Base de données** | Tables avec leurs colonnes, clés et relations, fonctions SQL, buckets de stockage |

Chaque élément garde son fichier et sa ligne. L'analyse est **statique** : elle lit le code sans
l'exécuter, sans dépendance et sans réseau. Les 66 projets d'un hub réel sont analysés en environ
4 secondes.

## Les liaisons

| Liaison | Sens |
|---|---|
| **utilise** | Import ou injection d'un élément par un autre |
| **appel HTTP** | Un écran ou un service appelle une route de l'API (fetch, axios, requests, http Dart, Feign…) |
| **appelle une fonction** | Appel d'une fonction SQL ou edge (`supabase.rpc('fn')`, `functions.invoke('fn')`) |
| **lit / écrit** | Accès à une table (ORM, client Supabase/Firestore/Mongo, SQL brut) |
| **relation** | Clé étrangère entre deux tables |
| **correspond à** | Une entité ou un modèle et sa table |

Chaque liaison porte une source :

- **code** : la liaison est écrite telle quelle dans le code (un import, un `.from('orders')`).
- **déduit** : un rapprochement, par exemple un appel à `/api/orders/` relié à la route
  `GET /api/orders/{id}` parce que les chemins correspondent. À vérifier dans le code.

## Ce qui est détecté, par technologie

### JavaScript / TypeScript
- React, React Native, Expo, Next.js, Vue, Svelte, Angular (écrans seulement si le projet a un
  framework front ou du JSX).
- Express et routes d'API Next.js (`pages/api/`, `app/api/**/route.ts`).
- Suffixes classiques : `.controller`, `.service`, `.model`, `.repository`, `.entity`…
- Prisma (`schema.prisma`), Supabase (`from`, `rpc`, `functions.invoke`, `storage`), Firestore,
  Mongo, SQL dans des chaînes.
- Appels HTTP : `fetch`, `axios`, gabarits `` `${base}/orders/${id}` ``, concaténations
  `'/orders/' + id`, et les fonctions maison qui enveloppent `fetch` (`api('/x')`, `getJson('/x')`).
- Imports relatifs et alias `@/`.

### Python
- Interfaces Streamlit, Gradio, Tkinter, PyQt.
- FastAPI, Flask, Django (`urls.py`, y compris `include()` et ses préfixes), `http.server`
  (`do_GET` / `do_POST`).
- SQLAlchemy, SQLModel (`table=True`), modèles Django, requêtes ORM (`.objects`, `query()`).
- SQL dans des chaînes, y compris entre triples guillemets.
- Supabase (seulement si le fichier importe supabase), FAISS, Chroma.
- Les migrations (`migrations/`, `alembic/`) et les tests sont ignorés.

### Java / Spring
- `@RestController`, `@Controller`, `@RequestMapping` (préfixe de classe), `@GetMapping`…
- `@Service`, `@Repository`, interfaces qui étendent un `*Repository<…>`.
- `@Entity` et `@Table`, colonnes, `@ManyToOne`, `@OneToMany` (côté propriétaire seulement),
  `@Embeddable` (ses colonnes rejoignent la table de l'entité).
- Clients `@FeignClient` reliés aux routes du service cible (microservices).
- Les annotations comptent avant le nom du dossier : une entité rangée dans `service/` reste une
  entité.

### Dart / Flutter
- Écrans et widgets, services, modèles.
- Appels `http` / `Uri.parse('$baseUrl/x')`, Supabase.

### SQL
- `CREATE TABLE`, `ALTER TABLE … FOREIGN KEY`, `CREATE FUNCTION` (fonctions reliées aux tables
  qu'elles lisent ou écrivent).

### Fichiers ignorés
Dossiers de dépendances et de build, Javadoc générée, fichiers `.min.js`, jQuery, fichiers de
secrets (voir [confidentialité](confidentialite.md)).

## Lire le schéma

- Une colonne par couche, de gauche à droite.
- **Clique** sur un élément : tout ce qui en dépend et tout ce dont il dépend est surligné, le
  reste s'efface. Clique à nouveau pour revenir.
- Les puces de modules filtrent un projet à plusieurs modules (microservices, monorepo).
- Au-delà de 260 liaisons, seules les liaisons clés (HTTP, fonctions, lectures, écritures,
  relations) sont dessinées pour rester lisible.
- **Copier pour Claude** met le rapport en Markdown dans le presse-papiers. **.md** le télécharge.

La **Vue d'ensemble**, en tête de liste, résume tous les projets : type, stack, nombre de routes et
de tables.

## Le Markdown

`twincode archi <projet>` écrit le même contenu en Markdown : stack, résumé, puis une section par
couche avec chaque élément, son fichier:ligne et ses liaisons, les routes et les tables. C'est ce
que lit le skill avant une modification qui traverse plusieurs couches. Sans argument,
`twincode archi` affiche une ligne par projet : type, nombre d'écrans, de routes, de tables et de liaisons.

## Ajouter un framework

Le code est dans `twincode/architecture.py`, une fonction `_scan_<langage>` par langage. Ajoute une
petite fixture dans `tests/fixtures/archi/` et un test dans `tests/test_architecture.py` qui
vérifie les routes, tables et liaisons attendues. Voir [CONTRIBUTING.md](../CONTRIBUTING.md).
