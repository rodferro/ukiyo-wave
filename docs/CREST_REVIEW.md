I think Ukiyo Wave is a genuinely accomplished project. The composition, pigment handling, paper finish, and sense of depth are already convincing. It has developed a recognizable artistic identity of its own.

However, looking at your two references alongside the current gallery, **I think I understand why the crest has been so difficult to reproduce.** The difference goes considerably deeper than foam density or the shape of individual claws.

The generator is constructing a different kind of breaking wave.

## 1. What I see in the current artwork

![Current monumental wave](img/readme/top.jpg)

This is beautiful. But notice how the water remains a remarkably orderly, continuous ribbon all the way to its extremity. The foam forms an elegant, sculpted crown around it.

The impression is of a wave curling gracefully through space.

Your references give me a different impression. The water is **coming apart while it curls**. There is a sense of instability, weight and imminent collapse that I find particularly compelling.

Even the second reference, with almost everything reduced to black and white, retains that quality. That makes it an especially valuable reference for this project.

## 2. The five differences I think matter most

| Feature | Current Ukiyo Wave | Your references |
|---|---|---|
| Crest silhouette | Smooth arch with projecting hooks | Broad, irregular, breaking canopy |
| Foam structure | Large tapered talons with smaller descendants | Clusters of rounded, branching fingers |
| Water–foam boundary | Relatively clean separation | Deeply interlocking white and dark shapes |
| Wave body | Continuous, evenly flowing bands | Compressed, interrupted, partially obscured streams |
| Breaking action | Concentrated at the lip | Distributed across the upper face and shoulder |

### A. The crest is a canopy

This is probably the most important observation.

Look at the second reference. The crest has a broad upper mass that projects forward, with several separate groups of foam hanging from it. The underside is deeply articulated. Some fingers point outward, others downward, and others curl back into the water.

There is no single dominant hook that explains the entire silhouette.

Compare that with another current gallery piece.

![Monumental seed 7](img/curated/03_monumental_s7.jpg)

Here, the wave has a very legible underlying arc. You can mentally remove the white foam and reconstruct almost exactly where the blue water ends.

In your references, that reconstruction would be much harder. The crest has acquired a shape of its own.

**I would like the foam to participate in defining the silhouette of the wave itself.**

### B. The individual claws have a different anatomy

The current claws are quite sophisticated geometrically. They are beautiful little curved blades, often with a long taper, a sharp tip and a delicate inner crescent.

Your references contain a rather different vocabulary:

- Short, fleshy protrusions.
- Rounded knuckles before the terminal curl.
- Small bifurcations.
- Hooks growing out of shared, irregular masses.
- Concave spaces between fingers that are almost as expressive as the fingers themselves.
- Occasional longer claws that establish direction.

The first reference takes this much further, approaching a coral-like or branching botanical structure in places.

The current generator tends toward calligraphic elegance. The references have a more organic, cauliflower-like turbulence.

I would preserve some of the present elegant talons, but make them comparatively rare accents.

### C. The inner edge of the foam is just as important as the outer edge

This is the part I think the previous research has most underestimated.

Look closely at the black-and-white reference, particularly where the dark parallel water lines disappear into the crest.

The dark water penetrates the white foam in rounded tongues. White foam simultaneously descends between those tongues. Little curls appear inside the white mass, suggesting folds and overlapping layers.

There are effectively **two active coastlines**:

- The boundary between foam and sky.
- The boundary between foam and water.

Most of Ukiyo Wave's visual complexity is concentrated on the first one.

The second boundary is comparatively quiet, even in the more intricate examples.

I suspect that redesigning this inner boundary would produce a surprisingly large improvement, even if the outer silhouette initially stayed unchanged.

### D. The wave needs a secondary breaking structure

Both references have another important feature in common. Below the principal crest, another shelf of foam crosses part of the wave's face.

It gives the impression that several layers of water are overtaking one another.

The project has already explored something related through the old rider waves, and I agree with the decision to disable those by default. They could look like miniature waves pasted onto the main wave.

But the visual idea remains extremely important.

I would revisit it as **a fold within the main body**, sharing its curvature, pigment bands and flow. A small region of the wave face would overturn locally, producing an incomplete secondary crest without generating another entire wave.

That would also break up the long uninterrupted bands that currently make some waves feel almost architectural.

### E. The underlying wave is still a little too perfect

![Monumental seed 12](img/curated/04_monumental_s12.jpg)

The improvements to the trough, lip junction, and body bands have clearly helped. Nevertheless, some seeds still have a very regular relationship between the rising face and the descending lip.

Your references have:

- A heavy, broad shoulder.
- A relatively compact hollow.
- A thinner, more sharply curved throat.
- A forward-projecting head.
- A substantial mass of water behind and above the breaking point.

The curl feels slightly unbalanced, as though it could no longer sustain itself.

That imbalance is artistically desirable here.

## 3. Why the current algorithm struggles to get there

I went through the implementation as well as the research history, particularly `FOAM.md`, `ASSESSMENT.md`, and the existing experimental comparisons.

The current architecture explains the visual result quite well.

| Implementation | Visual consequence |
|---|---|
| [`wave.py`](../ukiyo/wave.py) — spiral lip with a tapering offset underside | Strong, coherent underlying arc |
| [`crest_cap()`](../ukiyo/foam.py#L525) — continuous depth profile with irregularities and teeth | Relatively smooth white band |
| [`lip_crown()`](../ukiyo/foam.py#L618) — sites distributed along the lip | Foam organized primarily along a curve |
| [`talon()`](../ukiyo/foam.py#L464) — curvature increasing toward a pointed tip | Elegant, elongated hooks |
| [`carve_group()`](../ukiyo/carve.py#L120) — union and selective interior cuts | Clean, convincing carved masses |

These are all reasonable design decisions. Together they strongly favor the aesthetic you currently have.

The fundamental limitation, in my opinion, is that **the foam is organized primarily along a one-dimensional curve, while the reference foam behaves like a branching two-dimensional region.**

You can increase recursion, introduce more sites, improve collision resolution and vary the hook shapes, and still end up with an increasingly elaborate fringe along the same underlying arc.

I also rendered a small controlled comparison in memory using the current seed 7 portrait recipe at 800 × 1200, with flat rendering.

I compared:

- Current defaults.
- Maximum `fringe` and `intricacy`.
- Maximum `foam`, `fringe` and `intricacy`.
- The historical `foam_model=v1`.

Increasing the controls produced more detail and, in places, substantially larger hooks. The fundamental organization of the crest remained recognizable. The older model introduced some interesting irregularity but lost much of the coherence achieved by `carved`.

I don't think there is a combination of existing sliders that will reliably get you to these references.

## 4. What I would investigate next

Your backlog already contains the beginnings of the right answer in **W06 — Reference-density foam family** and **W07 — Breaker diversity and integrated folds**.

I would elevate these now. The original assessment recommended postponing major foam research until the body, trough and composition had improved. Much of that work has subsequently happened.

I would approach this as a new experimental artistic family, provisionally called `cascade`, alongside `carved`.

### Experiment 1 — Construct the mass before the fingers

Start with a small number of overlapping, irregular foam lobes.

Each would have its own:

- Root position and width.
- Direction of movement.
- Forward projection.
- Downward sag.
- Degree of fragmentation.
- Relationship to neighboring lobes.

These masses would establish the entire crest silhouette before generating any fine fingers.

Some would be broad and relatively intact. Others would hang forward or descend over the face.

The existing union-and-carve machinery is a valuable foundation for this.

### Experiment 2 — Develop a different finger vocabulary

I would explore three scales of structure.

| Scale | Purpose |
|---|---|
| Large | Establish the weight, direction and asymmetry of the breaking head |
| Medium | Create recognizable branching groups and deep intervening bays |
| Small | Create the characteristic tiny curls, teeth and hooked extremities |

The existing research already identified that the current primary fingers are much larger than those in the historical print references.

I agree with that finding. However, simply shrinking the existing fingers would risk creating lace. The intermediate masses are essential.

I would also experiment with fingers that remain thick for most of their length, swell slightly before turning, and then taper abruptly.

### Experiment 3 — Let the water enter the foam

This is the experiment I am most curious about.

Use the existing body flow and cross-section chart to generate dark channels that penetrate the foam mass.

Some would:

- End in blunt rounded tips.
- Split into smaller channels.
- Become enclosed by a white curl.
- Fade into small, incomplete ink contours.

Simultaneously, short white tongues would extend back down the body along the same flow.

The goal would be to make the pigment bands appear to transform into foam.

I would be careful here to preserve the work already done to eliminate eye-shaped windows and accidental enclosed holes. Most of these channels should remain connected to the underlying water.

### Experiment 4 — Introduce the secondary fold

Only after the primary crest works would I investigate an integrated fold descending over the upper face.

This should reinforce the impression of collapsing water while leaving large, uninterrupted areas of dark pigment for contrast.

## 5. How I would judge the results

I would use the second attachment as the principal structural reference and the first as the principal reference for detail, density and color.

The black-and-white image is particularly useful because it removes so many distractions.

For the initial experiments, I would temporarily eliminate almost everything that makes Ukiyo Wave beautiful as a finished print:

- Paper texture.
- Grain.
- Bokashi.
- Color variation.
- Atmospheric effects.
- Background sea.
- Spray.

Then evaluate the wave in pure black and white.

If the crest communicates weight, branching, collapse and movement at thumbnail size, the experiment is working. If it requires hundreds of little details and a beautiful print finish to become convincing, the underlying construction still needs work.

I would begin with matched comparisons on monumental seeds **5, 7, 12 and 27**, retaining identical wave geometry wherever possible, before expanding to the broader robustness protocol.

## 6. What I would absolutely preserve

I would resist the temptation to rewrite the generator.

The project already has several unusually strong foundations:

- Resolution-independent geometry.
- Explicit wave construction and validity checks.
- The cross-section chart shared by pigment and engraving.
- The carved union and tapered outline machinery.
- Deterministic, independently controlled generation.
- A serious approach to experimental evidence and visual regression.
- An excellent print finish.

The current `carved` model is also worth keeping indefinitely. It has a distinctive, elegant quality that some compositions may benefit from more than the denser alternative.

There is no reason to sacrifice that aesthetic to pursue another one.

---

## My overall assessment

I think the project has reached the point where the remaining gap is primarily one of **artistic construction**.

You have already solved many of the difficult engineering problems. The next breakthrough will probably come from reconsidering what the crest is made of.

The current generator thinks of a crest as a curling body of water carrying a crown of foam.

Your references suggest a crest in which the upper body of water has begun to disintegrate into overlapping, branching masses, with the dark water still visible between them.

That distinction is subtle in words and enormous visually.

**My recommendation is to pursue a new, isolated crest model, beginning with the large foam masses and their interface with the water.** I would leave the fine claws until that structure is convincing.

I haven't changed any files, regenerated the gallery, or modified the repository. The additional comparison renders were performed entirely in memory.