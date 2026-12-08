# ADR-0002: Branching-Strategie für unser Team-Repository

- **Status:** Vorgeschlagen | Angenommen
- **Datum:**
- **Beteiligte:**

## Kontext


Wie viele sind wir, wie oft ändern wir etwas, was liegt im Repository (Pipeline,
Daten-Marken, ab Tag 12 Infrastruktur)? Was soll nie passieren?
Wir sind zuzweit, wir ändern unser code täglich


## Entscheidung

Beantworten Sie dabei diese Fragen in je einem Satz:

1. Welches Modell: GitHub Flow, Git Flow oder Trunk-based Development?

Github Flow, because our team is small and we make frequent, relatively small
changes
<git pull --rebase>
2. Wie heißen Branches, und wie lange lebt ein Branch höchstens?
Branches use descriptive name as fix/data-validation or vorlage/readme, they are
short-lived and deleted after rebasing
3. Wie viele Approvals braucht ein Pull Request, und wer reviewt (Rolle Reviewer
   der Woche)?
At least one approval from another team member. The reviewer checks if large
substantial changes have been done.
4. Welche Merge-Methode: Squash and merge, Merge-Commit oder Rebase?
rebase - personal reference 
5. Wie markieren wir ein Release (Tag `vX.Y.Z`), und wann erhöhen wir welche
   Stelle der Version?
We use Semantic Versioning (2.0.0)

6. Was ist mit Experimenten, die vielleicht nie nach main kommen?

## Betrachtete Alternativen


| Option                  | Vorteile                            | Nachteile                 |
| ----------------------- | ----------------------------------- | ------------------------- |
| GitHub Flow             | Simple, fast                        | Requires discipline       |
| Git Flow                | Structured releases                 | More complex              |
| Trunk-based Development | Easier isolation for large features | Integration happens later |

## Konsequenzen

Was wird einfacher, was schwieriger? Was prüfen wir an Tag 13, wenn die Pipeline
in GitHub Actions dazukommt?
- Simpler would be Versioning, errors can be early identified. 
- Harder would be that pull request needs atleast one approval.

