---
title: "INF230 worksheet B: ontology design and development"
subtitle: "Group 26 | Domain of knowledge: explainability and explanations"
date: "30 September 2026"
---

# B.1 Ontology requirements analysis

## B.1.a Vision and scope

**Vision.** Predictive models are used to support engineering and scientific
decisions. When such a decision is questioned afterwards, the explanation that
was given at the time is usually gone: it existed as a plot in a notebook or a
sentence in a meeting. Our domain of knowledge is what has to be said about an
explanation in order to store it, find it again, compare it with a competing
explanation, and judge whether it was any good.

**Inside the domain.**

- Explanations of the output of a predictive model for a single case, for a
  delimited group of cases, and for the model as a whole.
- The procedures by which explanations are obtained, and the distinction
  between reading a model's own structure and probing a fitted model from
  outside.
- The input features an explanation puts forward as bearing on the case.
- The agents involved: who produced the explanation, who answers for it, who it
  was written for.
- The respects in which explanations are better or worse, and the records of
  having assessed them.
- The decisions that rest on model output, and the documentation duty attached
  to them.

**Outside the domain.**

- The internal mathematics of the models themselves: architectures, loss
  functions, hyperparameters. We refer to a model, we do not describe it.
- The numerical machinery of the explanation procedures. We say that an
  attribution was computed, not how the sampling was done.
- Explanation in the general philosophical sense, covering causal explanation in
  the sciences and explanation in ordinary conversation. We are confined to
  explanations of model output and model behaviour.
- The subject matter the models are about. That is a different domain ontology,
  which ours would later be connected to.
- Uncertainty quantification. A neighbouring domain, worked on by groups 1 to 7.

## B.1.b Envisaged system

An **explanation registry** inside a modelling platform. Every time a deployed
model produces an output that feeds a recorded decision, the explanation issued
with it is deposited in the registry as structured data rather than as a picture.
The registry serves three functions: developers query it to see which methods
have been used on which model class and how well they held up; users retrieve
the explanation belonging to a specific output at a level of detail matched to
them; auditors query it to establish whether the documentation duty was met.

Our domain ontology is the schema layer of that registry. The competency
questions below are the queries the registry has to be able to answer.

## B.1.c Personas

Three members of the group each took one persona and wrote two competency
questions from inside it.

### Persona 1: Ada Nordmo, model developer

Ada, 31, is a research engineer in a modelling group of eight people. She fits
gradient boosted trees and neural networks on process data and hands the fitted
models over to a deployment team. She is measured on whether her models hold up
on new data, and increasingly on whether the explanations shipped with them
survive review. She knows the literature on attribution methods but has no way
of telling which of them her group has already tried on a model like hers, or
how they scored. She works in Python and thinks in terms of model versions.
**She needs**: to reuse the group's accumulated experience with explanation
methods instead of rediscovering it. **She is frustrated by**: explanation
choices being made per project and never written down.

### Persona 2: Bjørn Haugland, process engineer

Bjørn, 52, runs a production line and receives model output as a recommended
setpoint. He has thirty years of domain knowledge and no training in machine
learning. He will override the model when it contradicts his experience, and he
is right often enough that this matters. When he overrides it, he wants to know
what the model thought was decisive, in terms of the physical quantities he
controls. An explanation written for Ada is useless to him, and an explanation
that is merely reassuring is worse than none.
**He needs**: the explanation for one specific recommendation, in his own
vocabulary. **He is frustrated by**: being shown feature importance plots whose
axes he cannot interpret.

### Persona 3: Carla Ruiz, external auditor

Carla, 44, audits algorithmic decision support on behalf of a certification
body. She does not evaluate models. Her question is whether the organisation can
produce, for each decision in the high risk class, an explanation that existed at
the time, that somebody signed for, and that was checked against stated criteria.
She works through samples and needs to be able to establish absence, not only
presence. Her finding is binary and has to withstand challenge.
**She needs**: to enumerate the gaps in the documentation of a population of
decisions. **She is frustrated by**: organisations that can show her good
explanations for the cases they chose to show her.

## B.1.d Competency questions and fulfilment

Fulfilment refers to the taxonomy in B.2 and the TTL file in B.3.

### Ada Nordmo, model developer

**CQ1.** Which explanation methods can be applied to a given predictive model,
and does each of them read off the structure of the model or probe the fitted
model from outside?

> *Fulfilled.* `ExplanationMethodSpecification` with the property
> `applicableTo` ranging over `PredictiveModel`; the distinction asked for is the
> partition into `IntrinsicExplanationMethod` and `PostHocExplanationMethod`,
> declared disjoint.

**CQ2.** For a given explanation, which qualities have been assessed, by what
kind of assessment, and with what result?

> *Fulfilled, with a known weakness.* `hasAssessmentReport` leads from
> `Explanation` to `AssessmentReport`, `assessesQuality` from there to the
> quality tree under `ExplanationQuality`, and `documentedBy` back to the
> `ExplanationAssessment` process, which is partitioned into
> `FunctionalAssessment` and `HumanSubjectAssessment`. Tried against the ABox,
> the query returns both the functional fidelity assessment and the human
> subject comprehensibility assessment of the same explanation, the first
> adequate and the second not. The weakness is that the
> numerical result is carried by one datatype property per report subclass
> (`fidelityScore`, `comprehensibilityScore`). Adding a quality therefore means
> adding a property. A single `hasQualityValue` with the quality identified by
> `assessesQuality` would be better and is the first change we intend to make.

### Bjørn Haugland, process engineer

**CQ3.** Which explanation is available for a given model output, and which input
features does it put forward as salient?

> *Fulfilled for the question as asked, not for the obvious follow up.*
> `hasExplanation` from `ModelOutput` reaches the explanation;
> `identifiesSalientFeature` reaches `FeatureSpecification`, which carries
> `featureName` and is partitioned into `NumericFeature` and
> `CategoricalFeature`. What the ontology cannot yet state is *how much* each
> feature contributed, because a weight belongs to the pair of explanation and
> feature, not to either of them. That requires reifying the attribution as a
> class of its own, which we left out to keep the taxonomy at three levels.

**CQ4.** Which of the explanations of a given model output are addressed to
someone with my level of prior knowledge?

> *Partially fulfilled.* `intendedFor` relates an explanation to an `Agent`, and
> `requiredExpertiseLevel` records the level needed. The level is an
> `xs:string` on the scale lay, practitioner, specialist, which nothing enforces.
> A SKOS concept scheme with three `skos:Concept` instances would make the scale
> explicit and is a straightforward next step.

### Carla Ruiz, auditor

**CQ5.** Who answers for a given explanation, and when was it issued?

> *Fulfilled.* `accountableAgent` ranging over `Agent`, so that either a
> `HumanAgent` or an `OrganisationalAgent` can be named, and `generatedAt` with
> range `xs:dateTime`.

**CQ6.** Which system decisions in the high risk class rest on a model output
that has no explanation with an adequate assessment report?

> *Fulfilled at query level, not at entailment level.* The path exists:
> `SystemDecision` with `riskClass`, `informedBy` to `ModelOutput`,
> `hasExplanation` to `Explanation`, `hasAssessmentReport` to `AssessmentReport`,
> `deemedAdequate` as `xs:boolean`. But the question is negative, and OWL rests
> on the open world assumption: from the fact that no explanation is recorded it
> does not follow that none exists. No reasoner will return Carla's answer. A
> SPARQL query with `FILTER NOT EXISTS` will, because it treats the queried
> graph as the whole world. This is a limit of the formalism rather than of our
> ontology, and it is the reason her requirement is met by a query and not by
> inference. If the closure were to be asserted rather than assumed, SHACL would
> be the right instrument.

## B.1.e Revisiting the vision

Two things moved during the process.

The vision started out as "explanations of AI systems". Carla's questions made it
clear that the object of the documentation duty is the *decision*, not the model
output, and that the two come apart: several outputs may feed one decision, and a
decision may be taken against the model. `SystemDecision` and `informedBy` were
added for that reason, and the scope statement was rewritten to name decisions
explicitly.

Bjørn's second question forced the addressee into the ontology. Our first concept
list treated an explanation as a relation between an explanation and a model
only. It is a three place affair: something is an explanation of something *for
someone*. That is what `intendedFor` and `requiredExpertiseLevel` are there for,
and it is why the quality tree splits into epistemic and pragmatic. Fidelity can
be settled without asking anyone; comprehensibility cannot.

We kept the vision and revised the ontology, rather than the other way around.

---

# B.2 Ontology design and drafting

## B.2.a Concepts and relationship types

Concepts, grouped by the root they ended up under:

| Root | Concepts |
|---|---|
| information object | explanation, local / cohort / global explanation, explanandum, model output, system decision, feature specification, numeric / categorical feature, explanation method specification, intrinsic / post hoc method, assessment report, fidelity / comprehensibility report |
| agent | human agent, model developer, domain expert, auditor, organisational agent, regulatory authority, model provider |
| computational artefact | predictive model, transparent / opaque model, dataset, training / reference dataset |
| explanation process | explanation generation, attribution computation, surrogate fitting, explanation assessment, functional / human subject assessment |
| explanation quality | epistemic quality, fidelity, completeness, pragmatic quality, comprehensibility, actionability |

Relationship types: `explains` with its inverse `hasExplanation`,
`producedByMethod`, `applicableTo`, `identifiesSalientFeature`, `intendedFor`,
`accountableAgent`, `producedIn`, `appliesMethod`, `performedBy`,
`usesReferenceData`, `trainedOn`, `hasAssessmentReport`, `assessesQuality`,
`documentedBy`, `outputOf`, `informedBy`, `describesFeatureOf`.

Attributes: `generatedAt`, `requiredExpertiseLevel`, `fidelityScore`,
`comprehensibilityScore`, `deemedAdequate`, `modelIdentifier`, `featureName`,
`riskClass`.

## B.2.b Top down design: alignment with DOLCE

The alignment was used to sort the concept list and is not asserted in the TTL
file, which B.2 leaves as a free choice.

| Our concept | Subsumed under, in DOLCE Lite |
|---|---|
| information object, and everything under it | `non-agentive-social-object` (endurant, non-physical, social) |
| explanation method specification | `non-agentive-social-object`; it is a plan, and would be a `description` in the DnS extension |
| human agent | `agentive-physical-object` |
| organisational agent | `agentive-social-object` |
| computational artefact, predictive model, dataset | `non-agentive-social-object` for the artefact as such; a particular running copy would be a `non-agentive-physical-object` |
| explanation process and all subclasses | `accomplishment` (perdurant, event, bounded, with a product) |
| explanation quality and all subclasses | `quality` |

Three points where the alignment is not clean, and which we decided rather than
glossed over:

1. **Our root `Agent` has no single DOLCE parent.** Human agents are agentive
   physical objects, organisational agents are agentive social objects, and
   DOLCE separates them high up. Our root is a union across that split. We kept
   it because every competency question that mentions an agent is indifferent to
   which kind it is: Carla needs to name whoever answers for an explanation,
   and that may be a person or a body. Aligning strictly would have split our
   taxonomy for no gain in the queries we have to answer.

2. **`quality` is as far down as we can go.** DOLCE partitions quality into
   physical, temporal and abstract according to what the quality inheres in.
   Our qualities inhere in explanations, which are social objects, and that is
   not one of the three cases. We align to `quality` without choosing.

3. **Pragmatic qualities are relational.** In DOLCE a quality inheres in exactly
   one entity. Comprehensibility does not: it holds between an explanation and a
   group of addressees. Strictly it should be reconstructed as a DOLCE
   description and situation rather than as a quality. We treat it as a quality
   because the competency questions only ever ask for a recorded value, and the
   assessment report already names the group. The cost is that we cannot state
   that the same explanation is comprehensible to Ada and not to Bjørn without
   two reports.

## B.2.c Bottom up design: genus-differentia definitions

Nine definitions, all in the TTL file as `skos:definition`. In each the genus
proximus is itself a class in the ontology and lies inside the domain, so the
definition can be resolved without leaving it.

| Species | Genus proximus | Differentia |
|---|---|---|
| local explanation | explanation | its explanandum is a single model output for one specific input case |
| cohort explanation | explanation | its explanandum is the set of outputs over a delimited subset of the input domain, neither one case nor the whole domain |
| global explanation | explanation | its explanandum is the behaviour of the model across its entire admissible input domain |
| intrinsic explanation method | explanation method specification | it reads off the structure of a model that was constrained to be human readable while being fitted |
| post hoc explanation method | explanation method specification | it probes an already fitted model from outside, without altering it |
| fidelity report | assessment report | it records how closely the explanation agrees with the model it explains |
| comprehensibility report | assessment report | it records how far a stated group of addressees restated the content correctly |
| opaque model | predictive model | its input to output mapping cannot be surveyed by a competent human in the form in which it was fitted |
| auditor | human agent | they check, on behalf of a body other than the model provider, whether recorded explanations satisfy a stated norm |

## B.2.d Taxonomy

Five trees, exactly three levels, no class with more than one superclass.

```
information object
 |- explanation                          -> local | cohort | global explanation
 |- explanandum                          -> model output | system decision
 |- feature specification                -> numeric | categorical feature
 |- explanation method specification     -> intrinsic | post hoc method
 |- assessment report                    -> fidelity | comprehensibility report

agent
 |- human agent                          -> model developer | domain expert | auditor
 |- organisational agent                 -> regulatory authority | model provider

computational artefact
 |- predictive model                     -> transparent | opaque model
 |- dataset                              -> training | reference dataset

explanation process
 |- explanation generation               -> attribution computation | surrogate fitting
 |- explanation assessment               -> functional | human subject assessment

explanation quality
 |- epistemic quality                    -> fidelity | completeness
 |- pragmatic quality                    -> comprehensibility | actionability
```

46 classes: 5 at the top level, 13 at the second, 28 at the third.

**On disjointness.** We declared it where we are prepared to defend it: the three
explanation scopes, the two method kinds, the two model kinds, the two feature
kinds, the two report kinds, the two quality kinds, the process kinds, and human
against organisational agents. We deliberately did *not* declare it in two
places. The three kinds of human agent overlap, because one person can be both
model developer and domain expert. And `InformationObject` is not disjoint from
`ComputationalArtefact`, because a fitted model can be regarded either as
something that executes or as content that says something; forcing a choice
there would make the ontology wrong in one of its two uses.

---

# B.3 Ontology implementation

File: `explanation-g26.ttl`.

External namespaces: RDF, RDFS, XML Schema, OWL, SKOS. No DOLCE import, no
schema.org, no other domain ontology, as required at this stage.

Contents: 46 named classes, 18 object properties, 8 datatype properties,
41 `skos:definition` assertions, 2 `owl:AllDisjointClasses` axioms and 13
`owl:disjointWith` assertions, and 4 existential restrictions, on `Explanation`,
`LocalExplanation`, `GlobalExplanation` and `AssessmentReport`.

The five root classes carry `rdfs:comment` rather than `skos:definition`. This is
deliberate: their genus proximus would have to be a DOLCE universal, which the
ontology does not import at this stage, so a genus-differentia definition is not
available for them. All 41 classes below the root level have one.

The file also carries a small illustrative ABox of 22 individuals, marked as such
and not required by the worksheet. It is there so the six competency questions
can be tried against a populated graph and so that unintended entailments
surface when a reasoner is run. It includes one high risk decision with no
explanation at all, so that CQ6 has something to find.

## Checks carried out

- The file parses as Turtle.
- No class has more than one named superclass, so the taxonomy is a tree and
  contains no diamonds.
- Maximum taxonomic depth is three: 5 classes at level one, 13 at level two,
  28 at level three.
- No namespaces beyond RDF, RDFS, XML Schema, OWL and SKOS are referenced.
- All six competency questions were written as SPARQL and run against the ABox.
  Each returns the expected answer, and CQ6 returns the undocumented high risk
  decision and not the documented one. The queries are in
  `competency-questions.rq`, included for completeness although B.1 does not
  ask for them.
