/* Données de blocs UNO Studio Web — complétées d’après V37_main.py. */
window.UNO_BLOCKS = {
  "CATS": {
    "ENTRÉES": [
      [
        "Lire un bouton",
        "button"
      ],
      [
        "Lire une broche numérique",
        "digital_read"
      ],
      [
        "Lire une entrée analogique",
        "analog_read"
      ],
      [
        "Membrane switch 4x4",
        "membrane_switch"
      ],
      [
        "Joystick",
        "joystick"
      ],
      [
        "Encodeur rotatif",
        "rotary_encoder"
      ],
      [
        "Récepteur IR",
        "ir_receiver"
      ],
      [
        "Capteur de son",
        "sound_sensor"
      ],
      [
        "Capteur d'eau",
        "water_sensor"
      ],
      [
        "HC-SR501 PIR",
        "pir"
      ],
      [
        "DHT11 température / humidité",
        "dht11"
      ],
      [
        "Photo-résistance",
        "photoresistor"
      ],
      [
        "Thermistance",
        "thermistor"
      ],
      [
        "Potentiomètre 10K",
        "potentiometer"
      ],
      [
        "Interrupteur à bille (Tilt)",
        "tilt"
      ],
      [
        "Ultrasonic Sensor",
        "ultrasonic"
      ]
    ],
    "SORTIES": [
      [
        "Allumer la LED intégrée",
        "builtin_led"
      ],
      [
        "Écrire HIGH / LOW",
        "digital_write"
      ],
      [
        "PWM",
        "pwm"
      ],
      [
        "Servo Motor SG90",
        "servo_sg90"
      ],
      [
        "Active buzzer",
        "active_buzzer"
      ],
      [
        "Passive buzzer",
        "passive_buzzer"
      ],
      [
        "Relais 5V",
        "relay"
      ],
      [
        "Moteur / ventilateur 3-6V",
        "fan_motor"
      ],
      [
        "LED RGB",
        "rgb_led"
      ],
      [
        "LED couleur",
        "led"
      ]
    ],
    "LOGIQUE": [
      [
        "SI / SINON",
        "if_else"
      ],
      [
        "SI",
        "if"
      ],
      [
        "TANT QUE",
        "while"
      ],
      [
        "RÉPÉTER",
        "repeat"
      ],
      [
        "ET",
        "and"
      ],
      [
        "OU",
        "or"
      ],
      [
        "NON",
        "not"
      ],
      [
        "Comparer",
        "compare"
      ],
      [
        "Arrêter le programme",
        "stop_program"
      ],
      [
        "Recommencer au début",
        "restart_program"
      ]
    ],
    "TEMPS": [
      [
        "Attendre",
        "delay"
      ],
      [
        "Chronomètre",
        "timer"
      ]
    ],
    "VARIABLES": [
      [
        "Créer une variable",
        "var_create"
      ],
      [
        "Modifier une variable",
        "var_set"
      ],
      [
        "Lire une variable",
        "var_get"
      ]
    ],
    "COMMUNICATION": [
      [
        "Envoyer sur le port série",
        "serial_write"
      ],
      [
        "Recevoir du port série",
        "serial_read"
      ],
      [
        "Effacer le port série",
        "serial_clear"
      ],
      [
        "RC522 RFID",
        "rfid"
      ],
      [
        "DS1307 RTC",
        "rtc_ds1307"
      ]
    ],
    "CAPTEURS / MODULES": [
      [
        "GY-521 (MPU6050)",
        "gy521"
      ]
    ],
    "AFFICHAGE": [
      [
        "LCD1602 16 broches",
        "lcd1602"
      ],
      [
        "LCD1602 + puce 74HC595",
        "lcd595"
      ],
      [
        "MAX7219",
        "max7219"
      ],
      [
        "1 digit 7 segments",
        "sevenseg1"
      ],
      [
        "4 digit 7 segments",
        "sevenseg4"
      ]
    ],
    "MOTEURS": [
      [
        "Stepper Motor",
        "stepper"
      ],
      [
        "ULN2003 Stepper Motor",
        "uln2003_stepper"
      ],
      [
        "L293D",
        "l293d"
      ]
    ],
    "COMPOSANTS": [
      [
        "Prototype Expansion Module",
        "info_prototype"
      ],
      [
        "Power Supply",
        "info_power"
      ],
      [
        "830 tie-points breadboard",
        "info_breadboard"
      ],
      [
        "Pile 9V + clip",
        "info_battery"
      ],
      [
        "Adaptateur 9V 1A",
        "info_adapter"
      ],
      [
        "Résistance",
        "info_resistor"
      ],
      [
        "Diode rectifier",
        "info_diode"
      ],
      [
        "Condensateur électrolytique 100uF / 10uF",
        "info_electrolytic"
      ],
      [
        "Transistor NPN PN2222 / S8050",
        "info_transistor"
      ],
      [
        "Condensateur céramique 104 / 22pF",
        "info_ceramic"
      ]
    ]
  },
  "COLORS": {
    "ENTRÉES": "#2563eb",
    "SORTIES": "#16a34a",
    "LOGIQUE": "#eab308",
    "TEMPS": "#f97316",
    "VARIABLES": "#9333ea",
    "COMMUNICATION": "#0891b2",
    "CAPTEURS / MODULES": "#14b8a6",
    "AFFICHAGE": "#8b5cf6",
    "MOTEURS": "#f43f5e",
    "COMPOSANTS": "#64748b",
    "PERSONNALISÉ": "#db2777"
  },
  "DEFAULTS": {
    "button": {
      "broche": "2",
      "nom": "bouton"
    },
    "digital_read": {
      "broche": "2",
      "nom": "valeur"
    },
    "analog_read": {
      "broche": "A0",
      "nom": "valeur"
    },
    "membrane_switch": {
      "r1": "2",
      "r2": "3",
      "r3": "4",
      "r4": "5",
      "c1": "6",
      "c2": "7",
      "c3": "8",
      "c4": "9",
      "touche": "A"
    },
    "joystick": {
      "x": "A0",
      "y": "A1",
      "bouton": "2",
      "nom_x": "joystick_x",
      "nom_y": "joystick_y"
    },
    "rotary_encoder": {
      "clk": "2",
      "dt": "3",
      "sw": "4",
      "nom": "encodeur"
    },
    "ir_receiver": {
      "broche": "2"
    },
    "sound_sensor": {
      "broche": "A0",
      "nom": "son"
    },
    "water_sensor": {
      "broche": "A0",
      "nom": "eau"
    },
    "pir": {
      "broche": "2",
      "nom": "mouvement"
    },
    "dht11": {
      "broche": "2",
      "nom_temp": "temperature",
      "nom_hum": "humidite"
    },
    "photoresistor": {
      "broche": "A0",
      "nom": "lumiere"
    },
    "thermistor": {
      "broche": "A0",
      "resistance": "10000",
      "nom": "temperature"
    },
    "potentiometer": {
      "broche": "A0",
      "nom": "potentiometre"
    },
    "tilt": {
      "broche": "2",
      "nom": "inclinaison"
    },
    "ultrasonic": {
      "trig": "7",
      "echo": "6",
      "nom": "distance"
    },
    "builtin_led": {
      "etat": "HIGH"
    },
    "digital_write": {
      "broche": "13",
      "etat": "HIGH"
    },
    "pwm": {
      "broche": "9",
      "valeur": "128"
    },
    "servo_sg90": {
      "broche": "9",
      "angle": "90"
    },
    "active_buzzer": {
      "broche": "8",
      "etat": "HIGH"
    },
    "passive_buzzer": {
      "broche": "8",
      "frequence": "1000",
      "duree": "200",
      "unite_duree": "millisecondes"
    },
    "relay": {
      "broche": "7",
      "etat": "HIGH"
    },
    "fan_motor": {
      "broche": "5",
      "vitesse": "200"
    },
    "rgb_led": {
      "r": "9",
      "g": "10",
      "b": "11",
      "rouge": "0",
      "vert": "0",
      "bleu": "255"
    },
    "led": {
      "broche": "13",
      "etat": "HIGH",
      "couleur": "Rouge"
    },
    "if_else": {
      "expression": "digitalRead(2) == HIGH"
    },
    "if": {
      "expression": "digitalRead(2) == HIGH"
    },
    "while": {
      "expression": "digitalRead(2) == HIGH"
    },
    "repeat": {
      "fois": "10"
    },
    "and": {
      "gauche": "true",
      "droite": "true"
    },
    "or": {
      "gauche": "false",
      "droite": "false"
    },
    "not": {
      "expression": "false"
    },
    "compare": {
      "gauche": "0",
      "operateur": "==",
      "droite": "0"
    },
    "delay": {
      "millisecondes": "500",
      "unite": "millisecondes"
    },
    "timer": {
      "nom": "chronometre"
    },
    "var_create": {
      "nom": "valeur",
      "valeur": "0"
    },
    "var_set": {
      "nom": "valeur",
      "valeur": "0"
    },
    "var_get": {
      "nom": "valeur"
    },
    "serial_write": {
      "contenu": "Texte",
      "message": "Bonjour !",
      "variable": "valeur",
      "saut_ligne": "Oui"
    },
    "stop_program": {
      "description": "Arrête définitivement le programme (la carte ne fait plus rien jusqu’au prochain redémarrage)."
    },
    "restart_program": {
      "type": "Recommencer la boucle"
    },
    "lcd595": {
      "ds": "4",
      "shcp": "5",
      "stcp": "6",
      "brochage": "A : RS=Q1, E=Q3, D4-D7=Q4-Q7",
      "ligne": "0",
      "colonne": "0",
      "texte": "Bonjour !"
    },
    "serial_read": {},
    "serial_clear": {},
    "rfid": {
      "ss": "10",
      "rst": "9"
    },
    "rtc_ds1307": {
      "adresse": "0x68"
    },
    "gy521": {
      "adresse": "0x68"
    },
    "lcd1602": {
      "rs": "12",
      "e": "11",
      "d4": "5",
      "d5": "4",
      "d6": "3",
      "d7": "2",
      "ligne": "0",
      "colonne": "0",
      "texte": "Bonjour !"
    },
    "max7219": {
      "din": "11",
      "clk": "13",
      "cs": "10",
      "valeur": "5"
    },
    "sevenseg1": {
      "a": "3",
      "b": "4",
      "c": "5",
      "d": "6",
      "e": "7",
      "f": "8",
      "g": "9",
      "dp": "10",
      "chiffre": "8"
    },
    "sevenseg4": {
      "a": "2",
      "b": "3",
      "c": "4",
      "d": "5",
      "e": "6",
      "f": "7",
      "g": "8",
      "dp": "9",
      "d1": "10",
      "d2": "11",
      "d3": "12",
      "d4": "13",
      "nombre": "1234"
    },
    "stepper": {
      "in1": "8",
      "in2": "9",
      "in3": "10",
      "in4": "11",
      "pas": "2048",
      "vitesse": "8"
    },
    "uln2003_stepper": {
      "in1": "8",
      "in2": "9",
      "in3": "10",
      "in4": "11",
      "pas": "512",
      "vitesse": "8"
    },
    "l293d": {
      "in1": "4",
      "in2": "5",
      "enable": "6",
      "vitesse": "200",
      "sens": "AVANT"
    },
    "info_prototype": {
      "description": "Module d'extension / prototypage : aucun code direct."
    },
    "info_power": {
      "description": "Alimentation : respecter la tension et la masse commune."
    },
    "info_breadboard": {
      "description": "Plaque d'essai 830 points : composant de câblage, aucun code direct."
    },
    "info_battery": {
      "description": "Pile 9V + clip : alimentation externe, ne pas injecter 9V sur une broche 5V."
    },
    "info_adapter": {
      "description": "Adaptateur 9V 1A : alimentation externe adaptée au montage."
    },
    "info_resistor": {
      "description": "Résistance : composant passif, valeur selon le montage."
    },
    "info_diode": {
      "description": "Diode de redressement : composant passif."
    },
    "info_electrolytic": {
      "description": "Condensateur électrolytique : respecter la polarité."
    },
    "info_transistor": {
      "description": "Transistor NPN : utile pour commander des charges, avec résistance de base."
    },
    "info_ceramic": {
      "description": "Condensateur céramique 104 / 22pF : composant passif."
    }
  },
  "PARAM_OPTIONS": {
    "etat": [
      "HIGH",
      "LOW"
    ],
    "operateur": [
      "==",
      "!=",
      ">",
      "<",
      ">=",
      "<="
    ],
    "sens": [
      "AVANT",
      "ARRIÈRE",
      "STOP"
    ],
    "couleur": [
      "Rouge",
      "Jaune",
      "Bleu",
      "Vert",
      "Blanc"
    ],
    "unite": [
      "millisecondes",
      "secondes",
      "minutes",
      "heures"
    ],
    "unite_duree": [
      "millisecondes",
      "secondes",
      "minutes",
      "heures"
    ],
    "contenu": [
      "Texte",
      "Variable ou valeur",
      "Texte puis variable"
    ],
    "saut_ligne": [
      "Oui",
      "Non"
    ],
    "type": [
      "Recommencer la boucle",
      "Redémarrer la carte (setup compris)"
    ],
    "brochage": [
      "A : RS=Q1, E=Q3, D4-D7=Q4-Q7",
      "B : D4-D7=Q0-Q3, RS=Q4, E=Q5"
    ]
  },
  "CATEGORY_OPTIONS": [
    "ENTRÉES",
    "SORTIES",
    "LOGIQUE",
    "TEMPS",
    "VARIABLES",
    "COMMUNICATION",
    "CAPTEURS / MODULES",
    "AFFICHAGE",
    "MOTEURS",
    "COMPOSANTS",
    "Mes blocs"
  ]
};
