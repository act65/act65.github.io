---
title: Pixel loss can't see where the ink should go
subtitle: Fitting lines, blobs and dots to a picture by gradient descent, first with a pixel loss and then with a transport loss.
layout: post
categories:
    - research
description: "Gradient descent through a rasteriser stalls when a stroke does not overlap its target: the pixel-loss gradient on position is zero for a hard line and exponentially small for a Gaussian blob. A Wasserstein-2 loss gives every bit of ink a direction at any distance. Worked on small 2D examples, with the cases where transport also falls short."
tags:
  - research
  - machine-learning
  - mathematics
  - optimal-transport
---

A friend asked why models that generate images pixel by pixel work so well, while models that generate drawings (strokes, SVG paths) are so much harder to train. One part of the answer has nothing to do with networks. Take the simplest version of the problem: you have a target image and a handful of strokes, you can render the strokes to pixels with a differentiable rasteriser, and you run gradient descent on the stroke parameters. The chain rule works. The gradient it returns is often useless.

This post looks at that gradient on four small problems, a line, a blob, a field of dots and a line drawing, and then at what changes when the loss measures how far ink has to move instead of how much each pixel differs.

In short:
- For a hard-edged line that does not touch its target, the pixel loss is flat. Its gradient carries no information about where the target is.
- For a soft blob the gradient on position is not zero, but it falls off like a Gaussian in the distance. The large gradients are the ones that fade and smear the blob.
- With many marks, each one mostly sees its neighbours. They push each other apart.
- A Wasserstein-2 loss tells every bit of ink where to go, with a pull proportional to the distance. On the dots it solves the problem exactly.
- On line drawings transport gets the ink onto the target and then stalls. Every bit of ink is still being told to move, but the requests cancel when they are added up over a straight stroke.
- Strokes that can bend stall later. Giving each stroke its own colour removes the stall, if the target comes coloured the same way.
- Transport cannot create or remove ink.

The code for every figure and number is in [`code/pixel-loss-vs-transport/`](https://github.com/act65/act65.github.io/blob/master/code/pixel-loss-vs-transport/figures.py). There are no networks in it; gradients are exact autodiff through a small rasteriser.

## Setup

An image is a function $\mu(x)$ giving the amount of ink at position $x$. A renderer turns parameters $\theta$ (endpoints, centres, widths) into an image $\mu_\theta(x)$, and $\nu(x)$ is the target. The pixel loss is

$$ L_{\text{pixel}}(\theta) = \tfrac12 \int \big(\mu_\theta(x) - \nu(x)\big)^2 \, dx , $$

with the integral a sum over pixels. Everything below is on a 96 by 96 canvas, with distances in pixels.

## A line

Draw a stroke 3 pixels wide with a hard edge, anti-aliased over one pixel, and slide it sideways away from an identical target.

![Pixel loss for a hard-edged line as it moves away from its target]({{ site.baseurl }}/assets/pixel-loss-vs-transport/line.png)

> The stroke (blue) and its target (grey) at two offsets, then the pixel loss and the size of its gradient against the offset. The loss rises while the two overlap and is flat from about 4 px: between 5 and 30 px it stays within 134.3 to 134.5. The gradient reaches 56 while they overlap. Beyond that it is a ripple of at most 5.7 that changes sign every pixel; that is anti-aliasing, not information about the target.

Once the stroke and the target stop overlapping, the loss is the ink in the stroke plus the ink in the target, wherever the stroke is. Moving it changes nothing. Gradient descent started 20 pixels away has no reason to go left or right.

## A blob

A common response is to soften the marks. Replace the line with a Gaussian blob with centre $c$, width $w$ and total ink $m$,

$$ \mu(x) = \frac{m}{2\pi w^2} \exp\!\Big(-\frac{\lVert x - c\rVert^2}{2w^2}\Big), $$

and let the target be a blob with parameters $c^\ast, w^\ast, m^\ast$. Now the loss is smooth in $c$ and has a closed form. With $d = \lVert c - c^\ast\rVert$ and $s^2 = w^2 + w^{\ast 2}$, the gradient on position has size

$$ \Big\lVert \frac{\partial L_{\text{pixel}}}{\partial c} \Big\rVert = \frac{m\, m^\ast}{2\pi s^2} \cdot \frac{d}{s^2} \cdot \exp\!\Big(-\frac{d^2}{2 s^2}\Big). $$

It points the right way, but it decays like a Gaussian in $d$. A few widths away it is far below the gradients on the other parameters.

![Gradients of the pixel loss for a Gaussian blob, and what descent does with them]({{ site.baseurl }}/assets/pixel-loss-vs-transport/blob.png)

> Left: size of the gradient on the blob's position, log-width and log-ink against its distance from the target, for two blobs of width 4 px and ink 100. The position gradient peaks at 5.3 when the blobs are 5.5 px apart. At 30 px (7.5 widths) it is $3.6 \times 10^{-5}$, while the gradients on width and ink are both about 50. Right: Adam (step size 0.05) from 30 px away. By step 100 the blob has spread to width 16 and dropped to 35 ink, almost invisible. That gives it some overlap with the target, and by step 1000 it has pulled back to an exact fit.

So the first thing descent does to a blob that cannot see its target is erase it: lower the ink and spread what is left. For one blob with a free width this happens to work, because a blob spread wide enough touches the target and then has something to follow. It is a blur that the optimiser discovered for itself. It stops working as soon as the width is fixed, or there are other marks nearby.

## What the pixel loss measures

There is a way to write the gradient that makes the pattern clear. Suppose a small change in $\theta$ moves the ink around without creating any: the ink at $x$ moves with some velocity $v_\theta(x)$. (For a blob's centre, $v_\theta(x)$ is the same at every $x$; for a line's endpoint it is largest near that endpoint.) Then for any loss $F$,

$$ \frac{\partial F}{\partial \theta} = \int \frac{\partial \varphi(x)}{\partial x} \cdot v_\theta(x)\; \mu_\theta(x)\, dx , $$

where $\varphi(x)$ is how much $F$ changes when a little ink is added at $x$. The gradient is an average, over the ink you currently have, of how well its motion lines up with the slope of $\varphi$. The loss only enters through that slope.

For the pixel loss, $\varphi(x) = \mu_\theta(x) - \nu(x)$. The formula then says two things.

- The average is over $\mu_\theta$, so only places that have ink now can contribute.
- At those places, if the target is somewhere else, $\nu(x) = 0$ and $\varphi(x) = \mu_\theta(x)$. The slope the ink feels is the slope of the mark itself.

A mark that does not overlap the target sees only itself. The slope of its own image points downhill from its middle, so the only thing the loss can ask for is to spread out. And if there are other marks nearby, it sees those too.

## Many dots

Thirty blobs of fixed width, starting in a clump, with a target of thirty blobs arranged as a face. Only the centres are free.

![Direction each loss pushes each blob at the start]({{ site.baseurl }}/assets/pixel-loss-vs-transport/dots-arrows.png)

> The direction of the first descent step for every blob. For the two pixel losses the arrows are drawn at a fixed length to show direction only; for transport they are drawn at full length and end on the target. Under the pixel loss the blobs push directly away from each other: the average cosine between a blob's push and the direction of the target is $-0.05$ ($-0.04$ with blur).

![Thirty blobs fitted to a face under three losses]({{ site.baseurl }}/assets/pixel-loss-vs-transport/dots.png)

> Adam, step size 0.4 px, 600 steps. Pixel loss: the clump bursts, 19 of the 30 blobs leave the canvas, and 2 of the 30 target dots end up covered. Blurred pixel loss (the same squared error summed over blurs of 0, 1, 2, 4, 8 and 16 px): 9 covered, 17 blobs gone. Transport: all 30 covered, to within 0.001 px.

![Animation of the three runs]({{ site.baseurl }}/assets/pixel-loss-vs-transport/dots.gif)

The pixel loss charges for overlapping ink, because two blobs on the same pixel cost more than the same two blobs apart. With no target in view, separating is the only way to lower the loss, and blobs that drift off the canvas lower it further.

Blurring the residual before squaring it is the standard fix, and it does help: a blur of width $\sigma$ lets a mark feel the target from about $\sigma$ away. Here it brings in the blobs that pass close to the face. But the repulsion is blurred too, and nothing tells the blobs to share the target out between them, so several settle on the same part of the mouth while most of the ring stays empty.

## A loss that measures movement

The third row uses a different notion of error. Treat both images as piles of ink with the same total, and ask for the cheapest way to rearrange one into the other, where moving an amount of ink a distance $r$ costs that amount times $r^2$. The cheapest plan sends the ink at $x$ to some $T(x)$, and the cost of that plan is the squared Wasserstein-2 distance:

$$ W_2^2(\mu, \nu) = \min_{T} \int \lVert x - T(x) \rVert^2 \, \mu(x)\, dx , \qquad \text{where } T \text{ moves } \mu \text{ onto } \nu . $$

For the loss $F = \tfrac12 W_2^2(\mu_\theta, \nu)$, the slope that goes into the gradient formula is

$$ \frac{\partial \varphi(x)}{\partial x} = x - T(x). $$

Compare this with the pixel loss. The slope at a piece of ink is now the displacement to where that ink belongs. It is defined wherever there is ink, it points at the target from any distance, and it grows with the distance instead of dying off. Because $T$ has to account for all of the target, two pieces of ink are never both sent to the same place: the plan shares the target out.

When each image is $n$ points of equal weight, $T$ is the best one-to-one matching between the two sets, which a linear assignment solver finds exactly. The loss is the mean squared distance between matched points. The matching only changes at isolated parameter values, so differentiating with the matching held fixed gives the exact gradient almost everywhere. For the dots I used one point per blob, at its centre. Each blob then moves in a straight line toward its match, which is what the arrows in the figure above show.

## A line drawing

Dots are the friendly case, because every mark is a point that is free to go wherever its ink is sent. Strokes are harder. Here the target is a five-stroke star and the strokes start as tally marks. Each stroke has two free endpoints and carries a fixed amount of ink, so a longer stroke is fainter. For transport I put 40 equal points of ink along each stroke.

![Five strokes fitted to a star under three losses]({{ site.baseurl }}/assets/pixel-loss-vs-transport/strokes.png)

> Adam, step size 0.4 px, 600 steps. The star's strokes are 57 px long. Pixel loss: one stroke finds a line of the star; the others stretch until they are faint and leave the canvas (final lengths up to 115 px on a 96 px canvas). Blurred pixel loss: two strokes land, three are lost the same way. Transport: all five strokes are over the star by step 150, but they settle as near-vertical bars across it, not along its lines.

![Animation of the three runs]({{ site.baseurl }}/assets/pixel-loss-vs-transport/strokes.gif)

The pixel losses fail the way the blob did. Stretching a stroke thins its ink, which lowers the loss, so strokes that cannot see the target erase themselves. Fixing every stroke's length to the length it needs removes that escape, and the pixel loss still fails: the strokes just stay where they are. Over the 21 fits described below it solves 1 with fixed lengths and 0 without.

Transport gets the ink to the right part of the canvas and then stops short. This is a different failure from the pixel loss, and it is worth looking at closely.

## Why transport stalls

At the stalled state, the loss is still telling the ink to move. What has gone to zero is the sum.

![The stalled state: pulls on each point of ink, and the same pulls along each stroke]({{ site.baseurl }}/assets/pixel-loss-vs-transport/stalled.png)

> Left: the five strokes where transport stalls, with an arrow from every point of ink to the place the transport plan sends it. The average arrow is 3.8 px long. Right: the sideways part of each arrow, plotted along its stroke. Every stroke is pulled one way in some stretches and the other way in others, and the ink of one stroke is being sent to four or five different lines of the star. Added up over a stroke, the pulls come to nothing: the net sideways pull is at most 0.003 px and the net turning pull at most 0.047 px, against an average sideways pull of 2.6 px per point. The gradient on the endpoints is 0.015, down from 30 at the start.

The gradient on a stroke's endpoint is the chain rule's sum over all the ink that endpoint moves. A straight stroke can do four things: shift, turn, slide along itself and stretch. What the ink is asking for is none of these. It is asking for each bar to be cut into pieces and the pieces sent to different lines. The part of that request a straight stroke can carry out has already been carried out, and what remains cancels.

This is not a coincidence of this picture. Descent keeps going until the pulls on every parameter cancel, so they cancel wherever it stops. The question is whether it can stop somewhere other than the target. When every bit of ink is free, as with the dots, it cannot. When the ink is tied into strokes, it can, and all 500 small random nudges I tried from this state made the transport cost worse.

Two checks that this is about the strokes and not about how I computed the loss. First, using 160 points per stroke instead of 40 leaves the stalled cost unchanged. Second, I ran the version in which the loss sees nothing but pixels: render both drawings to the 96 by 96 grid, compute the transport cost between the two images (with a small entropic blur of 1.5 px), take its derivative with respect to each pixel, and push that back to the endpoints through the renderer. It stalls on the same bars, 2.4 px from the target against 2.3 px for the point version. The script is [`pixel_w2_check.py`](https://github.com/act65/act65.github.io/blob/master/code/pixel-loss-vs-transport/pixel_w2_check.py).

## Letting the strokes bend

If the trouble is that a straight stroke cannot follow its ink, give it more ways to move. Replace each stroke by a chain of straight pieces with free joints, starting straight. I tried two versions. In the first the joints are free points, so a stroke can stretch as well as bend. In the second the pieces are rigid links of equal length that add up to the length of the target's line, so a stroke can bend but not stretch.

![Final fits to the star as strokes are given more joints, with free and with fixed length]({{ site.baseurl }}/assets/pixel-loss-vs-transport/flexible.png)

> Final state of the star fit under plain transport, with each stroke made of 1, 2, 4, 8 and 16 pieces. Top: free length. Bottom: fixed length. Grey is the target and colours mark the five strokes. A stroke carries a fixed amount of ink, so a piece is drawn fainter the more it has been stretched.

I ran this on three targets (the star, a three-stroke letter A and a six-stroke house), each from seven starts (tally marks, and six random scatters), 21 fits in all. "Solved" means the drawn lines end within 0.5 px of the target's lines on average.

| Pieces per stroke | Free length: solved, of 21 | Ink out of place (px) | Length drawn ÷ target | Fixed length: solved, of 21 | Ink out of place (px) |
|---|---|---|---|---|---|
| 1 (straight) | 2 | 3.6 | 0.80 | 6 | 3.7 |
| 2 | 2 | 2.3 | 0.96 | 0 | 3.2 |
| 4 | 6 | 1.8 | 1.20 | 5 | 2.3 |
| 8 | 12 | 1.1 | 1.35 | 6 | 1.8 |
| 16 | 17 | 0.9 | 1.63 | 8 | 1.7 |

> Medians over the 21 fits. "Ink out of place" is the Wasserstein-2 distance between the final ink and the target ink, measured with 160 points per stroke. "Length drawn ÷ target" is the total length of all strokes over the total length of the target's lines; with fixed length it is 1 by construction.

With free length, the more a stroke can bend, the less ink is left out of place. The limit of that trend is the dots, where every point is free and no ink is left out of place at all. So the stall is a property of what the marks can do, not of the loss.

It comes at a price. Nothing in the free version fixes how long a stroke is; it only fixes how much ink it carries. Straight strokes end up shorter than the lines they should cover. Bendy ones end up longer, 1.6 times the target's length at 16 pieces and up to 2.6 times in the worst fit, because a stroke that serves several lines has to travel between them and sometimes doubles back. The ink lands in the right places, since the connecting stretches are long and therefore faint. The picture is right and the drawing is not.

Fixing the length does not repair this. For straight strokes it helps, 6 solved against 2, and it happens to solve the star from tally marks. But a bendy stroke of fixed length does worse than one that can stretch, 8 solved against 17 at 16 pieces. It still ends up serving several lines, and now it has no spare length to travel between them, so it cuts the corners instead. The length was a symptom. The cause is that nothing says which stroke is responsible for which line. That is a discrete choice, and a loss that only sees ink has no way to express it.

## Colouring the strokes

The bendy strokes show what the stall is really about: which stroke is responsible for which line. Five interchangeable black strokes and a black star leave that open, and transport settles it one bit of ink at a time, which is how one bar ends up serving four lines.

Colour settles it in advance without telling the loss anything about strokes. Draw each stroke in its own colour, colour the target's lines the same way, and apply the loss to each colour channel separately and add the results up, as you would for any colour image. The loss still sees only pixels. Ink can now only be matched with ink of its own colour.

![Five coloured strokes fitted to a coloured star under transport]({{ site.baseurl }}/assets/pixel-loss-vs-transport/colour.png)

> Plain transport, applied channel by channel, with one colour per stroke. Faint lines are the target. The strokes stay straight and land on their own lines.

| Loss | Colour channels | Solved, of 21 |
|---|---|---|
| Transport | 1 (everything black) | 2 |
| Transport | 2 | 7 |
| Transport | 3 | 11 |
| Transport | one per stroke | 21 |
| Pixel | one per stroke | 0 |
| Blurred pixel | one per stroke | 0 |

> The same 21 fits as above, with straight strokes. With fewer channels than strokes, stroke $i$ and target line $i$ are drawn in channel $i$ modulo the number of channels, so strokes that share a channel can still get in each other's way.

With one colour per stroke every fit is solved, and the result degrades gracefully as strokes are made to share colours. Colour does nothing for the pixel loss, which still cannot see a target it does not overlap.

This is a fair comparison in the sense that both losses get the same images and neither is told what a stroke is. But the information has to come from somewhere, and here it comes from the target: someone has coloured its lines one by one. A black-and-white picture does not come with that. I also tried shaking the optimiser instead, in case the stall was a tie that only needed breaking: Gaussian noise on the endpoints, annealed to zero, solves 3 of 21 at 1 px and 5 at 3 px, and matching a random half of the ink at each step solves 1. It is not a tie. The strokes need to be told apart, and noise does not do that.

## What this leaves out

**Unequal ink.** $W_2$ compares two piles of the same size. Everything above was arranged so that held: same number of marks, same ink in each. A real drawing problem has to decide how many strokes to use and how dark to make them, and then some ink has to appear or disappear. Transport cannot do that at all, while fading in place is the one thing the pixel loss does well. A distance that allows both, moving ink and changing its amount, exists (the Wasserstein–Fisher–Rao distance, also called unbalanced optimal transport), and I think it is the right thing to try next. I wrote about the two ingredients separately in [an earlier post](https://act65.github.io/2027/blog/one-recipe-for-flow-matching-geometries/).

**Networks.** These are direct fits of a few parameters to one image. A network that outputs stroke parameters receives the same gradient through the chain rule, so I would expect the same failures, but I have not tested that here.

**Which stroke goes where, without colour.** For a black-and-white target the stall is the open end of this post. Two things I tried do get past it, but both compare more than pixels: charging for turning ink as well as moving it, so that ink on a line prefers ink on a line of the same direction, and matching whole strokes to whole strokes. Each solves all 21 straight-stroke fits. The first needs a direction for every bit of ink and the second needs the target given as strokes, so neither is a fair comparison with a pixel loss.

**Cost.** Exact matching takes time cubic in the number of points. The examples use at most 240. Larger problems need an approximate solver, and the approximation changes the gradient.

**Prior work.** None of this is new to people who fit strokes for a living. Differentiable rasterisers such as [DiffVG](https://people.csail.mit.edu/tzumao/diffvg/) made the chain rule available, and [Zou et al. (2021)](https://arxiv.org/abs/2011.08114) added an optimal-transport loss to stroke-based painting for exactly the reason in the first two sections: the pixel gradient vanishes when a stroke does not overlap its target.

What I wanted was the picture behind it. A pixel loss compares the two images one pixel at a time, so all it can ask a mark to do is get darker or lighter where it already is. A transport loss compares them by asking what would have to move, so it can tell every bit of ink where to go. Whether the marks are able to follow is a separate question, and for straight lines the answer is: only part of the way.
