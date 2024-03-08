# Akustische Levitation

This program calculates how sound can hold small objects in the air. Two bowls with 36 ultrasonic transducers each face
each other, and between them there are places where the air stays still. That is where the objects float.

I wrote it for my project at Jugend forscht 2024, the German youth science competition, and built the device as well.
The project won the Fraunhofer Talents special prize in Bavaria and the Mensa special prize in the regional round in
Munich. ([Deutsche Fassung weiter unten](#auf-deutsch))

<p>
  <img src="images/levitator.jpg" width="37%" alt="The device: two red bowls full of black transducers, one above the other. Between them a straight column of small white beads floats in the air.">
  <img src="images/swing.png" width="60%" alt="Calculated cross-section between the two bowls. Along the middle, dark spots where the pressure swings strongly alternate with white, still places. Circles mark the still places.">
</p>

Left: the device with beads floating in it. Right: the calculated field between the bowls. The darker the colour, the
stronger the pressure swings. The circles mark the still places in the middle. The program puts them 4.9 mm apart, and
the beads in the photo hang about 5 mm apart.

## Try it

You need Python 3.10 or newer.

```sh
git clone https://github.com/SpyMinerX/Akustische-Levitation.git
cd Akustische-Levitation
pip install -r requirements.txt
python main.py
```

This opens an overview:

![Four drawings: the arrangement of the transducers, the wave of a single one, the pressure of all 72 together, and the strength of the swing](images/overview.png)

Add a name to see one drawing:

| Command | What it shows |
| --- | --- |
| `python main.py bowls` | How the transducers are arranged |
| `python main.py wave` | The wave of a single transducer |
| `python main.py directivity` | How much sound a transducer sends in which direction |
| `python main.py field` | The pressure between the bowls at one moment |
| `python main.py swing` | How strongly the pressure swings, white places are still |
| `python main.py relief` | The swing around the centre as a landscape |
| `python main.py slice` | A slice that you can move through the field |
| `python main.py period` | The pressure at two points during one period |
| `python main.py animation` | The field during one period |

You can change the device and see what happens to the still places:

```sh
python main.py swing --height 12            # bowls 12 cm apart instead of 10
python main.py swing --in-phase             # both bowls swing together, the centre becomes loud
python main.py field --compare              # simple and more exact model side by side
python main.py animation --save field.gif   # save instead of opening a window
```

`python main.py --help` lists all settings.

## How it works

<img src="images/field.gif" width="330" alt="Animation: between the bowls, red and blue spots swap places again and again. The circles between them stay where they are.">

Each transducer swings 40,000 times per second and sends out waves that are 8.6 mm long. All of them are aimed at the
centre and are equally far away from it, so their waves arrive there in step. The upper bowl always swings against the
lower one. In the centre the waves therefore cancel each other out at every moment. Above and below it, high (red) and
low pressure (blue) keep swapping places, with a still place after each spot. The strong swings push light objects into
the still places.

The program treats a transducer as a flat piston. At the distance $d$ and the angle $\theta$ to its axis, it causes the
sound pressure

$$p = \frac{2 J_1(k a \sin\theta)}{k a \sin\theta} \cdot \frac{e^{i (k d - \varphi)}}{d}$$

Here $a$ is the radius of the transducer, $k = 2\pi/\lambda$ the wavenumber, $\varphi$ the phase and $J_1$ a Bessel
function. The program adds up the waves of all 72 transducers. The absolute value of the sum is the strength of the
swing.

The still places are more than half a wavelength (4.3 mm) apart, because most waves cross the axis at an angle.

### What it leaves out

- Sound that the bowls and the floating objects reflect.
- The force on the objects. The program only calculates the pressure.
- Differences between transducers. Real ones are never equally loud and never exactly in step.
- The area right in front of a transducer, closer than about 5 mm. The formula does not hold there.

### Files

- `levitation/levitator.py`: where the transducers sit and where they point
- `levitation/field.py`: the calculation
- `levitation/plots.py`: the drawings
- `tests/`: checks against facts that can be worked out by hand, run them with `pip install pytest` and `python -m pytest`

## Source

The device follows [TinyLev](https://doi.org/10.1063/1.4989995) by Asier Marzo, Adrian Barnes and Bruce W. Drinkwater
(*Review of Scientific Instruments* 88, 085105, 2017). The arrangement in rings of 6, 12 and 18 transducers comes from
there. The simulation in this repository is my own. It is a tidied-up version of the program from the competition.

## Licence

[MIT](LICENSE). You may use, change and share everything here if you keep the licence text.

## Auf Deutsch

Dieses Programm berechnet, wie Schall kleine Gegenstände in der Luft hält. Zwei Schalen mit je 36 Ultraschallwandlern
stehen sich gegenüber, und dazwischen gibt es Stellen, an denen die Luft ruht. Genau dort schweben die Gegenstände.

Ich habe es für mein Projekt „Akustische Levitation“ bei Jugend forscht 2024 geschrieben und auch das Gerät dazu gebaut.
Das Projekt bekam den Sonderpreis Fraunhofer Talents beim Landeswettbewerb Bayern und den Sonderpreis von Mensa beim
Regionalwettbewerb München Nord.

So startest du es: Python ab Version 3.10 installieren, die vier Zeilen unter [Try it](#try-it) ausführen, fertig. Mit
`python main.py swing` siehst du zum Beispiel, wo die Luft ruht, und mit `--height 12` rückst du die Schalen auf 12 cm
auseinander.

Alle Wandler zielen auf die Mitte und sind gleich weit von ihr entfernt. Die obere Schale schwingt immer gegen die
untere, deshalb heben sich die Wellen in der Mitte jederzeit auf. Darüber und darunter folgen weitere ruhige Stellen im
Abstand von 4,9 mm. Auf dem Foto hängen die Kügelchen etwa 5 mm auseinander.

Das Gerät folgt dem Aufbau von [TinyLev](https://doi.org/10.1063/1.4989995), die Simulation ist von mir. Sie ist eine
aufgeräumte Fassung des Programms aus dem Wettbewerb. Du darfst alles unter der [MIT-Lizenz](LICENSE) nutzen, ändern und
weitergeben.
