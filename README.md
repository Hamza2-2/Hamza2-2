<div align="center">

<picture>
  <source media="(max-width: 600px)" srcset="https://raw.githubusercontent.com/Hamza2-2/Hamza2-2/main/assets/header-mobile.svg">
  <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/Hamza2-2/Hamza2-2/main/assets/header-dark.svg">
  <img src="https://raw.githubusercontent.com/Hamza2-2/Hamza2-2/main/assets/header-light.svg" width="100%" alt="Hamza Afzal. Machine learning and software engineering.">
</picture>

### I build machine learning models and the applications that put them to use.

Open to software engineering and ML research roles · Islamabad, Pakistan

[**Email**](mailto:hamzaafzal.contact@gmail.com) &nbsp;·&nbsp; [**LinkedIn**](https://www.linkedin.com/in/hamza-afzal-754856253/) &nbsp;·&nbsp; [**Portfolio**](https://hamza2-2.github.io)

[Final-year&nbsp;project](#user-content-semantic-aware-digital-twin)&nbsp;| [Featured&nbsp;projects](#user-content-featured-projects)&nbsp;| [More&nbsp;projects](#user-content-more-projects)&nbsp;| [Toolkit](#user-content-toolkit)

</div>

## Semantic-Aware Digital Twin

**Final-year project** · [View repository](https://github.com/Hamza2-2/Semantic-Aware-Digital-Twin-Through-Mutli-Modal-Scene-Classificaiton-and-Event-Detection)

An emergency monitoring system for city spaces. It reads video and audio, identifies the scene, flags incidents and shows first responders where to go.

<p>
<picture>
  <source media="(max-width: 600px)" srcset="https://raw.githubusercontent.com/Hamza2-2/Hamza2-2/main/assets/system-mobile.svg">
  <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/Hamza2-2/Hamza2-2/main/assets/system-dark.svg">
  <img src="https://raw.githubusercontent.com/Hamza2-2/Hamza2-2/main/assets/system-light.svg" width="100%" alt="System diagram. A Flutter desktop app sends video and audio to a Flask inference service, where R(2+1)D-18 and CNN-14 or PaSST outputs are combined by late fusion into scene classes and events. The app also uses a Node.js and Express API backed by MongoDB, and OpenStreetMap with OSRM for maps and routes.">
</picture>
</p>

- **Flexible input:** uploaded files, the laptop camera and microphone, or network cameras (DroidCam, IP Webcam, RTSP)
- **Scene recognition:** 10 urban scenes from video, audio, or both combined through late fusion
- **Multi-scene analysis:** splits a clip into segments and classifies each one
- **Incident detection:** 9 emergency types from video actions, filtered by scene and rated by severity
- **Responder tools:** dashboard, incident map with driving routes, and prediction history with charts

**Accuracy:** 94%&nbsp;video&nbsp;(R(2+1)D-18) · 88.13%&nbsp;audio&nbsp;(PaSST)

`Flutter` `PyTorch` `Flask` `Node.js` `Express` `MongoDB` `OpenStreetMap`

## Featured projects

### [LLM Security Gateway](https://github.com/Hamza2-2/LLM-Security-Gateway)

Screens prompts for injection attempts and personal data before they reach a language model.

**Prompt** → injection scoring → PII analysis → policy → **allow, mask or block**

- Custom detectors for Pakistani CNIC numbers, API keys and internal IDs
- REST API for other applications, plus a desktop interface for testing
- Evaluation script with 15 test scenarios covering allow, mask and block decisions

`Python` `Microsoft Presidio` `Flask` `Tkinter`

### [Electricity Theft Detection](https://github.com/Hamza2-2/Electricity-Theft-Detection-ANN-FL)

Helps a utility decide which customers to inspect.

- A neural network reads 1,034 days of consumption and estimates the probability of theft
- Fuzzy rules combine that estimate with usage patterns into five suspicion grades
- Each result explains its reasons and recommends an action
- Desktop demo, with SVM and Random Forest baselines for comparison

`PyTorch` `scikit-fuzzy` `scikit-learn` `Tkinter`

### [Content Review Prioritisation](https://github.com/Hamza2-2/flyrank-ai-internship)

Tells a content editor which web pages to review first.

- Ranked review queue with reason codes that explain each priority
- Compares a rule-based method with machine learning models on unseen clients
- Built on 30,000 anonymised pages
- REST API with 12 integration tests and a [published write-up](https://hamza2-2.github.io/flyrank-ai-internship/)

`Python` `scikit-learn` `REST API`

### [Taste AI](https://github.com/Hamza2-2/Taste-AI-Smart-Food-Recommendation-Flutter-Application)

A recipe app that suggests what to cook.

- Recommendations from your ingredients and flavour preferences
- Recommendations from calorie and nutrient targets
- Accounts with OTP password reset

`Flutter` `Django` `scikit-learn`

### [Sattar Baksh Café](https://github.com/Hamza2-2/Sattar-Baksh-Cafe-and-Barista)

An online storefront for a coffee shop.

- Product search, filters, cart, wishlist and guest checkout
- Customer accounts with profile and purchase history
- Admin dashboard for managing products and orders

`React` `Express` `MySQL`

## More projects

| Project | What it does |
|:--|:--|
| [**SMS Spam Filter**](https://github.com/Hamza2-2/Spam-Classification) | Naive Bayes classifier with a desktop interface. **97% accuracy** |
| [**Emotion Recognition**](https://github.com/Hamza2-2/Emotion-Classification-AI) | ResNet50 reads 7 emotions from a webcam or still images |
| [**Image Captioning**](https://github.com/Hamza2-2/Image-Caption-Generation-AI) | VGG16 and an LSTM write captions, trained on Flickr8k |
| [**Roman Urdu Threat Flagging**](https://github.com/Hamza2-2/Threat-Detection-in-Roman-Urdu-from-YouTube-and-Reddit-Comments) | Keyword labelling of YouTube and Reddit comments |
| [**Classroom Language Compiler**](https://github.com/Hamza2-2/Compiler-Construction-Classroom-Language-CL) | JavaCC parser, semantic checks and three-address code |
| [**Campus Network Design**](https://github.com/Hamza2-2/College-Centric-Proprietary-Network) | RIPv2, EIGRP, DHCP and DNS in Packet Tracer |
| [**Smart Locker**](https://github.com/Hamza2-2/SecureSmart-Locker-IoT-Enabled-Security-System-with-Web-Interface-Digital-Logic-Design-DLD) | Arduino and ESP8266 lock with keypad and web control |
| [**Java Sockets**](https://github.com/Hamza2-2/java-socket-client-server) | TCP client and server |
| [**Flutter Collection**](https://github.com/Hamza2-2/Mobile-Application-Development-MAD) | 15 mobile practice apps |
| [**Wordscapes**](https://github.com/Hamza2-2/Wordscapes) | Word puzzle game in C++ |
| [**Pokémon Battle**](https://github.com/Hamza2-2/Pokemon-Game) | Battle game in C++ |

## Toolkit

| Area | Tools |
|:--|:--|
| **Languages** | Python · C++ · C · Java · Dart · JavaScript · SQL |
| **Machine learning** | PyTorch · TensorFlow · Keras · scikit-learn · OpenCV |
| **Web and mobile** | React · Node.js · Express · Flask · Django · Flutter |
| **Data and tools** | MongoDB · MySQL · Git · Arduino |

---

<div align="center">

Working on machine learning or software? [**Send me an email.**](mailto:hamzaafzal.contact@gmail.com)

</div>
