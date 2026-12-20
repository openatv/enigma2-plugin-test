# Skin widget examples, shared by the SkinWidgetShots plugin (screenshots)
# and site/build.py (GitHub Pages).
#
# Each example is drawn as its own screen at 0,0 with resolution 1280x720.
# data: content for named widgets and sources:
#   text      Label / StaticText text
#   value     Slider value (min / max optional, default 0..100)
#   items     MenuList strings, or dicts for a List source with a template
#   sel       Selected list index
#   scroll    True for a ScrollLabel
#   hidden    True to hide the widget after layout (eStack reflow)
# requires: enigma2 feature the example needs, the example is skipped without it.
# Pixmaps named backdrop.jpg, photo.jpg, poster.jpg, logo.png and folder are
# taken from the plugin's images folder.

HERO = {
    'id': 'hero',
    'w': 1280,
    'h': 720,
    'data': {
        'progress': {'value': 42},
        'signal': {'value': 78},
    },
    'xml': """<ePixmap position="0,0" size="e,e" pixmap="backdrop.jpg" scale="scale" />
<widget name="signal" position="e-150,40" size="110,110" orientation="orCircular" foregroundColor="#00FFE600" borderColor="#60FFFFFF" ringWidth="12" transparent="1" />
<eLabel position="e-150,40" size="110,110" text="78%" font="Bold;28" horizontalAlignment="center" verticalAlignment="center" transparent="1" />
<eRectangle position="0,e-230" size="e,230" backgroundColor="#FF000000,#30000000,vertical,1" />
<ePixmap position="50,e-185" size="170,102" pixmap="logo.png" alphatest="blend" scale="keepAspect" />
<eLabel position="250,e-190" size="700,52" text="101  Channel One HD" font="Bold;40" foregroundColor="#00FFFFFF" transparent="1" />
<eLabel position="e-220,e-190" size="170,52" text="20:15" font="Regular;40" horizontalAlignment="right" transparent="1" />
<eLabel position="250,e-128" size="90,36" text="20:00" font="Regular;28" foregroundColor="#00FFE600" transparent="1" />
<eLabel position="350,e-128" size="700,36" text="Evening News" font="Regular;28" transparent="1" />
<widget name="progress" position="250,e-82" size="e-300,8" backgroundColor="#80FFFFFF" foregroundColor="#00FFE600" cornerRadius="4" />
<eLabel position="250,e-62" size="90,36" text="20:30" font="Regular;26" foregroundColor="#00AAAAAA" transparent="1" />
<eLabel position="350,e-62" size="700,36" text="Nature: The Alps" font="Regular;26" foregroundColor="#00AAAAAA" transparent="1" />""",
}

SECTIONS = [
    {
        'id': 'basics',
        'title': 'Screen basics',
        'intro': 'Where things go and what colours mean. Everything else builds on this.',
        'examples': [
            {
                'id': 'basics-1',
                'title': 'Position and size',
                'note': 'Numbers are pixels from the top left. <code>e</code> is the full width or height of the parent, <code>e-20</code> is 20 less, <code>center</code> centres the widget.',
                'w': 640,
                'h': 260,
                'attrs': [
                    ('position', 'x,y – number, e-N, center'),
                    ('size', 'width,height – number, e, e-N'),
                    ('zPosition', 'Higher values are drawn on top'),
                ],
                'xml': """<eLabel position="20,20" size="200,60" text="20,20" backgroundColor="#00335577" font="Regular;22" horizontalAlignment="center" verticalAlignment="center" />
<eLabel position="e-220,20" size="200,60" text="e-220,20" backgroundColor="#00335577" font="Regular;22" horizontalAlignment="center" verticalAlignment="center" />
<eLabel position="center,center" size="240,60" text="center,center" backgroundColor="#00775533" font="Regular;22" horizontalAlignment="center" verticalAlignment="center" />
<eLabel position="20,e-60" size="e-40,40" text="position 20,e-60  size e-40,40" backgroundColor="#00337755" font="Regular;20" horizontalAlignment="center" verticalAlignment="center" />""",
            },
            {
                'id': 'basics-2',
                'title': 'Colours and transparency',
                'note': "The first two hex digits are transparency, the opposite of CSS: <code>00</code> is solid, <code>80</code> half see-through, <code>FF</code> invisible. Named colours from the skin's colour list work too.",
                'w': 640,
                'h': 220,
                'attrs': [
                    ('backgroundColor', '#AARRGGBB or a named colour'),
                    ('foregroundColor', 'Text or content colour, same format'),
                    ('transparent', '1 = no background at all'),
                ],
                'xml': """<ePixmap position="0,0" size="e,e" pixmap="backdrop.jpg" scale="scale" />
<eLabel position="20,40" size="135,140" text="#00104080" backgroundColor="#00104080" font="Regular;19" horizontalAlignment="center" verticalAlignment="center" />
<eLabel position="175,40" size="135,140" text="#40104080" backgroundColor="#40104080" font="Regular;19" horizontalAlignment="center" verticalAlignment="center" />
<eLabel position="330,40" size="135,140" text="#80104080" backgroundColor="#80104080" font="Regular;19" horizontalAlignment="center" verticalAlignment="center" />
<eLabel position="485,40" size="135,140" text="#C0104080" backgroundColor="#C0104080" font="Regular;19" horizontalAlignment="center" verticalAlignment="center" />""",
            },
        ],
    },
    {
        'id': 'elabel',
        'title': 'eLabel',
        'intro': 'Static text written straight into the skin. As <code>&lt;widget name="…"&gt;</code> the text comes from Python: <code>self["title"] = Label("Text")</code>.',
        'examples': [
            {
                'id': 'elabel-1',
                'title': 'Fonts',
                'note': '<code>font</code> is face and size. Faces are defined in the skin, usually Regular, Bold and Console.',
                'w': 640,
                'h': 190,
                'attrs': [
                    ('font', 'Face;size, e.g. Regular;24'),
                    ('text', 'Text to show, translated with _() when available'),
                ],
                'xml': """<eLabel position="20,20" size="600,40" text="Regular;28 – the default text font" font="Regular;28" foregroundColor="#00FFFFFF" transparent="1" />
<eLabel position="20,75" size="600,40" text="Bold;28 – titles and channel names" font="Bold;28" foregroundColor="#00FFE600" transparent="1" />
<eLabel position="20,130" size="600,40" text="Console;24 – 0123456789" font="Console;24" foregroundColor="#0088CCFF" transparent="1" />""",
            },
            {
                'id': 'elabel-2',
                'title': 'Alignment',
                'note': 'Horizontal and vertical alignment inside the label box.',
                'w': 640,
                'h': 290,
                'attrs': [
                    ('horizontalAlignment', 'left, center, right, block (justified)'),
                    ('verticalAlignment', 'top, center, bottom'),
                ],
                'xml': """<eLabel position="20,20" size="190,80" text="left / top" backgroundColor="#00223344" font="Regular;20" horizontalAlignment="left" verticalAlignment="top" />
<eLabel position="225,20" size="190,80" text="center / top" backgroundColor="#00223344" font="Regular;20" horizontalAlignment="center" verticalAlignment="top" />
<eLabel position="430,20" size="190,80" text="right / top" backgroundColor="#00223344" font="Regular;20" horizontalAlignment="right" verticalAlignment="top" />
<eLabel position="20,105" size="190,80" text="left / center" backgroundColor="#00223344" font="Regular;20" horizontalAlignment="left" verticalAlignment="center" />
<eLabel position="225,105" size="190,80" text="center / center" backgroundColor="#00335577" font="Regular;20" horizontalAlignment="center" verticalAlignment="center" />
<eLabel position="430,105" size="190,80" text="right / center" backgroundColor="#00223344" font="Regular;20" horizontalAlignment="right" verticalAlignment="center" />
<eLabel position="20,190" size="190,80" text="left / bottom" backgroundColor="#00223344" font="Regular;20" horizontalAlignment="left" verticalAlignment="bottom" />
<eLabel position="225,190" size="190,80" text="center / bottom" backgroundColor="#00223344" font="Regular;20" horizontalAlignment="center" verticalAlignment="bottom" />
<eLabel position="430,190" size="190,80" text="right / bottom" backgroundColor="#00223344" font="Regular;20" horizontalAlignment="right" verticalAlignment="bottom" />""",
            },
            {
                'id': 'elabel-3',
                'title': 'Background, corners and borders',
                'note': '<code>borderColor</code> draws around the box, <code>widgetBorderColor</code> inside it. <code>cornerRadius</code> can round single corners.',
                'w': 640,
                'h': 190,
                'attrs': [
                    ('borderColor / borderWidth', 'Border around the widget'),
                    ('widgetBorderColor / widgetBorderWidth', 'Border drawn inside the widget'),
                    ('cornerRadius', 'N or N;topLeft,topRight,… also top, bottom, left, right'),
                    ('backgroundColor', 'A gradient: start[,center],end,horizontal|vertical[,alphablend]'),
                ],
                'xml': """<eLabel position="20,20" size="290,60" text="Bordered box" font="Regular;22" backgroundColor="#00222222" borderColor="#00888888" borderWidth="2" cornerRadius="6" horizontalAlignment="center" verticalAlignment="center" />
<eLabel position="330,20" size="290,60" text="12;topLeft,topRight" font="Regular;20" backgroundColor="#00333333" borderColor="#00AAAAAA" borderWidth="1" cornerRadius="12;topLeft,topRight" horizontalAlignment="center" verticalAlignment="center" />
<eLabel position="20,110" size="290,60" text="Inner border" font="Regular;22" backgroundColor="#00111111" widgetBorderColor="#004488FF" widgetBorderWidth="2" cornerRadius="8" horizontalAlignment="center" verticalAlignment="center" />
<eLabel position="330,110" size="290,60" text="Gradient background" font="Regular;22" backgroundColor="#00224466,#00336699,horizontal" cornerRadius="30" horizontalAlignment="center" verticalAlignment="center" />""",
            },
            {
                'id': 'elabel-4',
                'title': 'Shadow and outline',
                'note': 'Both help text stay readable on top of pictures.',
                'w': 640,
                'h': 200,
                'attrs': [
                    ('shadowColor / shadowOffset', 'Shadow colour and x,y offset'),
                    ('textBorderColor / textBorderWidth', 'Outline around each character'),
                ],
                'xml': """<ePixmap position="0,0" size="e,e" pixmap="backdrop.jpg" scale="scale" />
<eLabel position="20,20" size="600,50" text="Plain text" font="Bold;34" foregroundColor="#00FFFFFF" transparent="1" />
<eLabel position="20,75" size="600,50" text="With shadowColor and shadowOffset" font="Bold;34" foregroundColor="#00FFFFFF" shadowColor="#00000000" shadowOffset="3,3" transparent="1" />
<eLabel position="20,130" size="600,50" text="With textBorderColor" font="Bold;34" foregroundColor="#00FFFFFF" textBorderColor="#00000000" textBorderWidth="2" transparent="1" />""",
            },
            {
                'id': 'elabel-5',
                'title': 'Wrap, no wrap and ellipsis',
                'note': 'Labels wrap long text by default. <code>padding</code> keeps text away from the edges.',
                'w': 640,
                'h': 190,
                'attrs': [
                    ('wrap', 'wrap, noWrap, ellipsis'),
                    ('padding', 'N or left,top,right,bottom'),
                ],
                'xml': """<eLabel position="20,20" size="190,150" text="This text is longer and will be wrapped automatically." wrap="wrap" padding="8" font="Regular;22" backgroundColor="#00223344" />
<eLabel position="225,20" size="190,150" text="This text is longer and will be cut off." wrap="noWrap" padding="8" font="Regular;22" backgroundColor="#00223344" />
<eLabel position="430,20" size="190,150" text="This text is longer and ends with dots." wrap="ellipsis" padding="8" font="Regular;22" backgroundColor="#00223344" />""",
            },
            {
                'id': 'elabel-6',
                'title': 'Scrolling text',
                'note': 'For text that does not fit. <code>mode=bounce</code> scrolls back and forth instead of looping.',
                'w': 640,
                'h': 130,
                'attrs': [
                    ('scrollText', 'direction, stepDelay, startDelay, endDelay, stepSize, mode'),
                    ('mode', 'cached, bounce, bounceCached, roll'),
                ],
                'xml': """<eLabel position="20,20" size="600,40" text="This is a very long scrolling ticker text that moves from right to left." font="Regular;26" backgroundColor="#00222222" scrollText="direction=left,stepDelay=80,startDelay=1000,endDelay=2000,stepSize=2,mode=cached" />
<eLabel position="20,75" size="320,40" text="Channel name that is too long" font="Regular;26" backgroundColor="#00222222" scrollText="direction=left,stepDelay=60,startDelay=500,endDelay=1500,stepSize=2,mode=bounce" />""",
            },
            {
                'id': 'elabel-7',
                'title': 'Font scale',
                'note': 'Top: no <code>fontScale</code>, the text is cut off. Below: <code>fontScale</code> shrinks the font, or condenses it with <code>width</code>, only as far as needed and never below the floor.',
                'w': 640,
                'h': 150,
                'attrs': [
                    ('fontScale', 'size;N shrinks the size, width;N condenses the characters'),
                    ('N', 'Positive = absolute floor, negative = at most N below font, omitted = -4'),
                ],
                'xml': """<eLabel position="20,20" size="300,50" text="Channel One HD Extra" font="Regular;32" wrap="noWrap" backgroundColor="#00222222" />
<eLabel position="20,80" size="300,50" text="Channel One HD Extra" font="Regular;32" fontScale="size;18" backgroundColor="#00222222" />
<eLabel position="340,80" size="280,50" text="Channel One HD Extra" font="Regular;32" fontScale="width;16" backgroundColor="#00222222" />""",
            },
        ],
    },
    {
        'id': 'erectangle',
        'title': 'eRectangle',
        'intro': 'A plain shape without text or picture: backgrounds, dividers, frames and badges.',
        'examples': [
            {
                'id': 'erectangle-1',
                'title': 'Corners',
                'note': 'Round all corners, some of them, or make a circle with a radius of half the size.',
                'w': 640,
                'h': 260,
                'attrs': [
                    ('cornerRadius', 'N or N;corners'),
                    ('backgroundColor', 'Two or three colours and a direction make a gradient'),
                    ('borderColor / borderWidth', 'Frame around the shape'),
                ],
                'xml': """<eRectangle position="20,20" size="100,100" backgroundColor="blue" cornerRadius="10;topLeft" />
<eRectangle position="140,20" size="100,100" backgroundColor="blue" cornerRadius="10;topRight" />
<eRectangle position="260,20" size="100,100" backgroundColor="blue" cornerRadius="20;bottom" />
<eRectangle position="380,20" size="100,100" backgroundColor="blue" cornerRadius="20;left" />
<eRectangle position="500,20" size="100,100" backgroundColor="blue" cornerRadius="50" />
<eRectangle position="20,140" size="100,100" backgroundColor="blue" borderColor="red" borderWidth="4" />
<eRectangle position="140,140" size="100,100" backgroundColor="blue" borderColor="red" borderWidth="4" cornerRadius="10" />
<eRectangle position="260,140" size="100,100" backgroundColor="blue,red,horizontal" cornerRadius="10" />
<eRectangle position="380,140" size="100,100" backgroundColor="blue,yellow,red,vertical" cornerRadius="10" />
<eRectangle position="500,140" size="100,100" backgroundColor="blue,red,horizontal" borderColor="red" borderWidth="4" cornerRadius="50" />""",
            },
            {
                'id': 'erectangle-2',
                'title': 'Overlay and badge',
                'note': 'A half-transparent rectangle over a picture, and a badge kept on top with <code>zPosition</code>.',
                'w': 640,
                'h': 230,
                'attrs': [
                    ('backgroundColor', '#60000000 lets the picture show through'),
                    ('zPosition', 'Keeps the badge above the picture'),
                ],
                'xml': """<ePixmap position="0,0" size="e,e" pixmap="backdrop.jpg" scale="scale" />
<eRectangle position="0,e-70" size="e,70" backgroundColor="#60000000" />
<eLabel position="20,e-60" size="500,50" text="Evening News" font="Bold;30" verticalAlignment="center" transparent="1" />
<eRectangle position="e-110,20" size="90,36" backgroundColor="#00E63946" cornerRadius="18" zPosition="2" />
<eLabel position="e-110,20" size="90,36" text="NEW" font="Bold;20" horizontalAlignment="center" verticalAlignment="center" transparent="1" zPosition="3" />""",
            },
        ],
    },
    {
        'id': 'epixmap',
        'title': 'ePixmap',
        'intro': 'Pictures from the skin folder. As <code>&lt;widget name="cover"&gt;</code> the picture is set from Python: <code>self["cover"] = Pixmap()</code>.',
        'examples': [
            {
                'id': 'epixmap-1',
                'title': 'Scaling',
                'note': 'Without <code>scale</code> the picture keeps its own size and is cut off. <code>scale</code> stretches it, <code>keepAspect</code> fits it in.',
                'w': 640,
                'h': 240,
                'attrs': [
                    ('scale', 'none/off, scale/stretch, keepAspect/on, width, height, fill'),
                    ('pixmap', 'Path relative to the skin folder'),
                ],
                'xml': """<eRectangle position="20,20" size="190,170" backgroundColor="#00333333" />
<ePixmap position="20,20" size="190,170" pixmap="photo.jpg" />
<eRectangle position="225,20" size="190,170" backgroundColor="#00333333" />
<ePixmap position="225,20" size="190,170" pixmap="photo.jpg" scale="scale" />
<eRectangle position="430,20" size="190,170" backgroundColor="#00333333" />
<ePixmap position="430,20" size="190,170" pixmap="photo.jpg" scale="keepAspect" />
<eLabel position="20,200" size="190,30" text="no scale" font="Regular;20" horizontalAlignment="center" transparent="1" />
<eLabel position="225,200" size="190,30" text="scale" font="Regular;20" horizontalAlignment="center" transparent="1" />
<eLabel position="430,200" size="190,30" text="keepAspect" font="Regular;20" horizontalAlignment="center" transparent="1" />""",
            },
            {
                'id': 'epixmap-2',
                'title': 'Corners, border and alpha',
                'note': 'Covers with rounded corners and a frame. <code>alphatest="blend"</code> keeps the transparent parts of a PNG, like this logo.',
                'w': 640,
                'h': 300,
                'attrs': [
                    ('alphatest', 'off, on, blend – how transparency in the PNG is used'),
                    ('cornerRadius', 'Rounds the picture'),
                    ('borderColor / borderWidth', 'Frame around the picture'),
                ],
                'xml': """<eRectangle position="0,0" size="e,e" backgroundColor="#00203040,#00402030,horizontal" />
<ePixmap position="20,10" size="185,278" pixmap="poster.jpg" scale="keepAspect" cornerRadius="12" />
<ePixmap position="225,10" size="185,278" pixmap="poster.jpg" scale="keepAspect" cornerRadius="12" borderColor="#00FFE600" borderWidth="4" />
<ePixmap position="430,90" size="190,114" pixmap="logo.png" alphatest="blend" scale="keepAspect" />""",
            },
        ],
    },
    {
        'id': 'eslider',
        'title': 'eSlider',
        'intro': 'Progress and level bars. Python: <code>self["progress"] = Slider(0, 100)</code>, then <code>self["progress"].setValue(60)</code> once the screen is shown.',
        'examples': [
            {
                'id': 'eslider-1',
                'title': 'Bars',
                'note': 'Horizontal or vertical, from either end. The foreground can be a gradient.',
                'w': 640,
                'h': 200,
                'data': {
                    'p1': {'value': 35},
                    'p2': {'value': 60},
                    'p3': {'value': 80},
                    'p4': {'value': 70},
                    'p5': {'value': 40},
                },
                'attrs': [
                    ('orientation', 'orHorizontal, orRightToLeft, orVertical/orTopToBottom, orBottomToTop'),
                    ('foregroundColor', 'Colour or gradient of the filled part'),
                    ('borderColor / borderWidth', 'Frame of the bar'),
                ],
                'xml': """<widget name="p1" position="20,30" size="480,14" backgroundColor="#00222222" foregroundColor="#00CCCCCC" borderColor="#00888888" borderWidth="1" />
<widget name="p2" position="20,80" size="480,14" backgroundColor="#00222222" foregroundColor="#00224466,#004488FF,horizontal" cornerRadius="7" />
<widget name="p3" position="20,130" size="480,14" backgroundColor="#00222222" foregroundColor="#00E63946" orientation="orRightToLeft" />
<widget name="p4" position="540,25" size="20,150" backgroundColor="#00222222" foregroundColor="#0044CC66" orientation="orBottomToTop" />
<widget name="p5" position="590,25" size="20,150" backgroundColor="#00222222" foregroundColor="#00FFE600" orientation="orTopToBottom" />""",
            },
            {
                'id': 'eslider-2',
                'title': 'Rings',
                'note': '<code>orientation="orCircular"</code> draws a ring instead of a bar. <code>borderColor</code> is the track behind it. A very thick ring becomes a pie with flat ends.',
                'w': 640,
                'h': 170,
                'requires': "orCircular",
                'data': {
                    'r1': {'value': 25},
                    'r2': {'value': 60},
                    'r3': {'value': 100},
                    'r4': {'value': 40},
                    'r5': {'value': 85},
                },
                'attrs': [
                    ('orientation', 'orCircular/orClockwise, orCounterClockwise'),
                    ('ringWidth', 'Stroke width, default a tenth of the diameter'),
                    ('foregroundColor', 'Arc colour'),
                    ('borderColor', 'Track colour, no track when missing'),
                ],
                'xml': """<widget name="r1" position="20,30" size="110,110" foregroundColor="#004488FF" orientation="orCircular" transparent="1" />
<widget name="r2" position="145,30" size="110,110" foregroundColor="#00FFE600" borderColor="#00404040" orientation="orCircular" ringWidth="12" transparent="1" />
<eLabel position="145,30" size="110,110" text="60%" font="Regular;24" horizontalAlignment="center" verticalAlignment="center" transparent="1" zPosition="1" />
<widget name="r3" position="270,30" size="110,110" foregroundColor="#0044CC66" orientation="orCircular" ringWidth="6" transparent="1" />
<widget name="r4" position="395,30" size="110,110" foregroundColor="#00E63946" borderColor="#00404040" orientation="orCounterClockwise" ringWidth="14" transparent="1" />
<widget name="r5" position="520,30" size="110,110" foregroundColor="#00FFE600" orientation="orCircular" ringWidth="55" transparent="1" />""",
            },
        ],
    },
    {
        'id': 'buttons',
        'title': 'Colour buttons',
        'intro': 'The red, green, yellow and blue keys. Python sets the text: <code>self["key_red"] = StaticText(_("Close"))</code>. With <code>ConditionalShowHide</code> a button disappears when its text is empty.',
        'examples': [
            {
                'id': 'buttons-1',
                'title': 'Key labels',
                'note': "The colours <code>key_red</code>, <code>key_green</code> and so on come from the skin's colour list.",
                'w': 640,
                'h': 80,
                'data': {
                    'key_red': {'text': 'Close'},
                    'key_green': {'text': 'Save'},
                    'key_yellow': {'text': 'Edit'},
                    'key_blue': {'text': 'Info'},
                },
                'attrs': [
                    ('source', 'Name of the StaticText in Python'),
                    ('conditional', 'Hides the widget when the source is empty'),
                ],
                'xml': """<widget source="key_red" render="Label" position="10,20" size="145,40" backgroundColor="key_red" foregroundColor="key_text" font="Regular;20" horizontalAlignment="center" verticalAlignment="center" conditional="key_red">
	<convert type="ConditionalShowHide" />
</widget>
<widget source="key_green" render="Label" position="165,20" size="145,40" backgroundColor="key_green" foregroundColor="key_text" font="Regular;20" horizontalAlignment="center" verticalAlignment="center" conditional="key_green">
	<convert type="ConditionalShowHide" />
</widget>
<widget source="key_yellow" render="Label" position="320,20" size="145,40" backgroundColor="key_yellow" foregroundColor="key_text" font="Regular;20" horizontalAlignment="center" verticalAlignment="center" conditional="key_yellow">
	<convert type="ConditionalShowHide" />
</widget>
<widget source="key_blue" render="Label" position="475,20" size="145,40" backgroundColor="key_blue" foregroundColor="key_text" font="Regular;20" horizontalAlignment="center" verticalAlignment="center" conditional="key_blue">
	<convert type="ConditionalShowHide" />
</widget>""",
            },
        ],
    },
    {
        'id': 'panel',
        'title': 'panel',
        'intro': 'A layout container without a look of its own. Children use <code>left</code>, <code>right</code>, <code>center</code> or <code>top</code>, <code>bottom</code> as position and are placed one after another.',
        'examples': [
            {
                'id': 'panel-1',
                'title': 'Horizontal layout',
                'note': '<code>left</code> children line up from the left, <code>right</code> ones from the right. A second number moves a child down.',
                'w': 640,
                'h': 120,
                'attrs': [
                    ('layout', 'horizontal or vertical'),
                    ('spacing', 'Gap between children'),
                    ('position (child)', 'left, right, center, optionally ,y'),
                ],
                'xml': """<panel position="10,10" size="620,100" layout="horizontal" spacing="10">
	<eLabel position="left" size="110,40" text="Left box" font="Regular;20" backgroundColor="#0044CC66" foregroundColor="#00000000" horizontalAlignment="center" verticalAlignment="center" />
	<eLabel position="left,50" size="140,40" text="Inner left box" font="Regular;20" backgroundColor="#00E63946" horizontalAlignment="center" verticalAlignment="center" />
	<eLabel position="right" size="110,40" text="Right box" font="Regular;20" backgroundColor="#0044CC66" foregroundColor="#00000000" horizontalAlignment="center" verticalAlignment="center" />
	<eLabel position="right,50" size="140,40" text="Inner right box" font="Regular;20" backgroundColor="#00E63946" horizontalAlignment="center" verticalAlignment="center" />
	<eLabel position="center,25" size="160,40" text="Centered box" font="Regular;20" backgroundColor="#00FFE600" foregroundColor="#00000000" horizontalAlignment="center" verticalAlignment="center" />
</panel>""",
            },
            {
                'id': 'panel-2',
                'title': 'Vertical layout',
                'note': 'The same with <code>top</code> and <code>bottom</code>. The first number moves a child right.',
                'w': 640,
                'h': 230,
                'attrs': [
                    ('position (child)', 'top, bottom, center, optionally x,'),
                ],
                'xml': """<panel position="10,10" size="620,210" layout="vertical" spacing="8">
	<eLabel position="top" size="220,40" text="Top box" font="Regular;20" backgroundColor="#0044CC66" foregroundColor="#00000000" padding="10" verticalAlignment="center" />
	<eLabel position="40,top" size="220,40" text="Inner top box" font="Regular;20" backgroundColor="#00E63946" padding="10" verticalAlignment="center" />
	<eLabel position="bottom" size="220,40" text="Bottom box" font="Regular;20" backgroundColor="#0044CC66" foregroundColor="#00000000" padding="10" verticalAlignment="center" />
	<eLabel position="40,bottom" size="220,40" text="Inner bottom box" font="Regular;20" backgroundColor="#00E63946" padding="10" verticalAlignment="center" />
	<eLabel position="320,center" size="220,40" text="Centered box" font="Regular;20" backgroundColor="#00FFE600" foregroundColor="#00000000" padding="10" verticalAlignment="center" />
</panel>""",
            },
        ],
    },
    {
        'id': 'estack',
        'title': 'eStack',
        'intro': 'Like a horizontal or vertical panel, but named widgets inside it close the gap when Python hides them.',
        'examples': [
            {
                'id': 'estack-1',
                'title': 'Buttons that move up',
                'note': 'Here <code>btn_yellow</code> is hidden from Python with <code>self["btn_yellow"].hide()</code>, so the blue button moves next to green.',
                'w': 640,
                'h': 80,
                'data': {
                    'btn_red': {'text': 'Close'},
                    'btn_green': {'text': 'Save'},
                    'btn_yellow': {'text': 'Edit', 'hidden': True},
                    'btn_blue': {'text': 'Info'},
                },
                'attrs': [
                    ('layout', 'horizontal or vertical'),
                    ('spacing', 'Gap between visible children'),
                ],
                'xml': """<eStack position="10,20" size="620,40" layout="horizontal" spacing="10">
	<widget name="btn_red" position="left" size="145,40" backgroundColor="key_red" font="Regular;20" horizontalAlignment="center" verticalAlignment="center" />
	<widget name="btn_green" position="left" size="145,40" backgroundColor="key_green" font="Regular;20" horizontalAlignment="center" verticalAlignment="center" />
	<widget name="btn_yellow" position="left" size="145,40" backgroundColor="key_yellow" font="Regular;20" horizontalAlignment="center" verticalAlignment="center" />
	<widget name="btn_blue" position="left" size="145,40" backgroundColor="key_blue" font="Regular;20" horizontalAlignment="center" verticalAlignment="center" />
</eStack>""",
            },
        ],
    },
    {
        'id': 'listbox',
        'title': 'Listbox',
        'intro': 'Lists are always named widgets. Simple lists use <code>name="list"</code> with <code>MenuList</code>, source based lists use <code>render="Listbox"</code> with a <code>List</code> source and can lay out each row with a template.',
        'examples': [
            {
                'id': 'listbox-1',
                'title': 'Simple list',
                'note': 'Font, row height and colours for normal and selected rows. The scrollbar appears because there are more rows than fit.',
                'w': 640,
                'h': 230,
                'pretty': True,
                'data': {
                    'list': {'sel': 1, 'items': ['Channel One HD', 'Channel Two HD', 'News 24', 'Sport Live', 'Kids Channel', 'Music Hits', 'Documentary', 'Weather']},
                },
                'attrs': [
                    ('itemHeight', 'Row height'),
                    ('backgroundColorSelected / foregroundColorSelected', 'Colours of the selected row'),
                    ('scrollbarMode', 'showNever, showAlways, showOnDemand'),
                    ('enableWrapAround', 'Jump from the last row to the first'),
                ],
                'xml': """<widget name="list" position="20,10" size="600,210" font="Regular;24" itemHeight="42" backgroundColor="#00111111" backgroundColorSelected="#00223366" foregroundColor="#00DDDDDD" foregroundColorSelected="#00FFFFFF" scrollbarMode="showOnDemand" scrollbarWidth="6" enableWrapAround="1" />""",
            },
            {
                'id': 'listbox-2',
                'title': 'Styled scrollbar',
                'note': 'Width, gap, colours, border and rounded ends of the scrollbar.',
                'w': 640,
                'h': 230,
                'pretty': True,
                'data': {
                    'list': {'sel': 0, 'items': ['Recordings', 'Timer list', 'Media player', 'Plugins', 'Settings', 'Information', 'Standby']},
                },
                'attrs': [
                    ('scrollbarWidth / scrollbarOffset', 'Width and gap to the list'),
                    ('scrollbarForegroundColor / scrollbarBackgroundColor', 'Thumb and track'),
                    ('scrollbarBorderColor / scrollbarBorderWidth', 'Frame'),
                    ('scrollbarRadius', 'Rounded ends'),
                ],
                'xml': """<widget name="list" position="20,10" size="600,210" font="Regular;24" itemHeight="42" backgroundColor="#00111111" backgroundColorSelected="#00223366" foregroundColor="#00DDDDDD" foregroundColorSelected="#00FFFFFF" scrollbarMode="showAlways" scrollbarWidth="10" scrollbarOffset="6" scrollbarBorderWidth="1" scrollbarBorderColor="#00444444" scrollbarForegroundColor="#004488FF" scrollbarBackgroundColor="#00222222" scrollbarRadius="5" />""",
            },
            {
                'id': 'listbox-3',
                'title': 'Row gradients and corners',
                'note': 'Each row gets its own gradient and rounded corners, the selected row a different one.',
                'w': 640,
                'h': 230,
                'pretty': True,
                'data': {
                    'list': {'sel': 1, 'items': ['Audio tracks', 'Subtitles', 'Picture format', 'Sleep timer', 'Service info']},
                },
                'attrs': [
                    ('itemGradient / itemGradientSelected', 'Row backgrounds'),
                    ('itemCornerRadius / itemCornerRadiusSelected', 'Row corners'),
                    ('itemSpacing', 'Gap between rows: x,y'),
                ],
                'xml': """<widget name="list" position="20,10" size="600,210" font="Regular;24" itemHeight="42" itemSpacing="0,4" backgroundColor="#00000000" itemGradient="#00222222,#00333333,vertical" itemGradientSelected="#00224466,#00336699,vertical" itemCornerRadius="8" itemCornerRadiusSelected="8" foregroundColor="#00CCCCCC" foregroundColorSelected="#00FFFFFF" transparent="1" />""",
            },
            {
                'id': 'listbox-4',
                'title': 'Template with icon and two lines',
                'note': 'The template places fields from each row: <code>index</code> names come from the <code>indexNames</code> of the Python <code>List</code>.',
                'w': 640,
                'h': 250,
                'pretty': True,
                'data': {
                    'mylist': {'sel': 0, 'items': [
                        {'Icon': 'folder', 'Name': 'Recordings', 'Description': '128 movies, 1.2 TB free'},
                        {'Icon': 'folder', 'Name': 'Timeshift', 'Description': 'Empty'},
                        {'Icon': 'folder', 'Name': 'USB stick', 'Description': '14 files'},
                        {'Icon': 'folder', 'Name': 'Network share', 'Description': 'Not connected'},
                    ]},
                },
                'attrs': [
                    ('template fonts', 'Font list, text uses font="0", "1", …'),
                    ('text / pixmap / rectangle / progress', 'Fields of a row, positioned inside the row'),
                    ('foregroundColorSelected (field)', 'Field colour when the row is selected'),
                ],
                'xml': """<widget source="mylist" render="Listbox" position="20,10" size="600,230" backgroundColor="#00111111" backgroundColorSelected="#00223366" foregroundColor="#00DDDDDD" foregroundColorSelected="#00FFFFFF" scrollbarMode="showOnDemand" scrollbarWidth="6">
	<template name="Default" fonts="Regular;24,Regular;17" itemHeight="62">
		<mode name="default">
			<pixmap index="Icon" position="8,7" size="48,48" alpha="blend" scale="centerScaled" />
			<text index="Name" position="70,4" size="520,30" font="0" horizontalAlignment="left" verticalAlignment="center" />
			<text index="Description" position="70,34" size="520,24" font="1" horizontalAlignment="left" verticalAlignment="center" foregroundColor="#00AAAAAA" foregroundColorSelected="#00FFFFFF" />
		</mode>
	</template>
</widget>""",
            },
            {
                'id': 'listbox-5',
                'title': 'Grid',
                'note': '<code>listOrientation="grid"</code> lays rows out as tiles, e.g. for the plugin browser.',
                'w': 640,
                'h': 280,
                'pretty': True,
                'data': {
                    'pluginlist': {'sel': 1, 'items': [
                        {'Icon': 'folder', 'Name': 'Media'},
                        {'Icon': 'folder', 'Name': 'Weather'},
                        {'Icon': 'folder', 'Name': 'Backup'},
                        {'Icon': 'folder', 'Name': 'Network'},
                        {'Icon': 'folder', 'Name': 'Picons'},
                        {'Icon': 'folder', 'Name': 'EPG'},
                        {'Icon': 'folder', 'Name': 'Radio'},
                        {'Icon': 'folder', 'Name': 'Tools'},
                    ]},
                },
                'attrs': [
                    ('listOrientation', 'vertical, horizontal, grid'),
                    ('itemWidth / itemHeight', 'Tile size'),
                    ('itemSpacing', 'Gap between tiles: x,y'),
                ],
                'xml': """<widget source="pluginlist" render="Listbox" position="20,10" size="600,260" listOrientation="grid" itemWidth="140" itemHeight="120" itemSpacing="12,12" itemCornerRadius="10" itemGradient="#00222233,#00333344,vertical" itemGradientSelected="#00224466,#00336699,vertical" backgroundColor="#00111111" scrollbarMode="showNever">
	<template name="Default" fonts="Regular;20">
		<mode name="default">
			<pixmap index="Icon" position="46,14" size="48,48" alpha="blend" scale="centerScaled" />
			<text index="Name" position="0,72" size="140,36" font="0" horizontalAlignment="center" verticalAlignment="center" />
		</mode>
	</template>
</widget>""",
            },
        ],
    },
    {
        'id': 'scrolllabel',
        'title': 'ScrollLabel',
        'intro': 'Long text that the user scrolls with up and down, e.g. event descriptions. Python: <code>self["text"] = ScrollLabel(longText)</code>.',
        'examples': [
            {
                'id': 'scrolllabel-1',
                'title': 'Scrollable text',
                'note': 'A scrollbar shows up when the text is longer than the widget.',
                'w': 640,
                'h': 220,
                'pretty': True,
                'data': {
                    'text': {'scroll': True, 'text': 'Nature: The Alps. A journey through the high mountains from Lake Geneva to Vienna, following the seasons. Ibex, marmots and golden eagles share the steep slopes with farmers who bring their cattle up to the summer pastures. The film shows how glaciers shaped the valleys and how the people living there adapt to a changing climate. With rare footage from the highest peaks.'},
                },
                'attrs': [
                    ('font', 'Font of the text'),
                    ('scrollbarMode', 'showOnDemand shows the bar only when needed'),
                ],
                'xml': """<widget name="text" position="20,10" size="600,200" font="Regular;22" backgroundColor="#00111111" foregroundColor="#00DDDDDD" scrollbarMode="showOnDemand" scrollbarWidth="6" />""",
            },
        ],
    },
]
