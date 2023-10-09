# School of Computing &mdash; Year 4 Project Proposal Form

> Edit (then commit and push) this document to complete your proposal form.
> Make use of figures / diagrams where appropriate.
>
> Do not rename this file.

## SECTION A

|                     |                         |
|---------------------|-------------------------|
|Project Title:       | TempoTalk               |
|Student 1 Name:      | Octavian Tiolan         |
|Student 1 ID:        | 18454112                |
|Student 2 Name:      | Nikita Anthony Goryachuk|
|Student 2 ID:        | 20434592                |
|Project Supervisor:  | Gareth Jones            |

> Ensure that the Supervisor formally agrees to supervise your project; this is only recognised once the
> Supervisor assigns herself/himself via the project Dashboard.
>
> Project proposals without an assigned
> Supervisor will not be accepted for presentation to the Approval Panel.

## SECTION B

> Guidance: This document is expected to be approximately 3 pages in length, but it can exceed this page limit.
> It is also permissible to carry forward content from this proposal to your later documents (e.g. functional
> specification) as appropriate.
>
> Your proposal must include *at least* the following sections.


### Introduction

> For our final year project, we will be creating a chatbot which reads and analyses a users input and recommends songs to them based on their perceived mood.

### Outline

> In recent years, AI has seen a large boom in popularity with the advent of applications like ChatGPT making chatbots and AI more accessible to the greater public, bringing forth a great deal of innovation and experimentation in the field. Many companies have caught wind of this AI boom and worked to incorporate them in their business, and many of them have experienced great success with it. One example would be "My AI" the conversational chatbot recently added to Snapchat in Febuary 2023 to great international success. Seeing the success of other AI and chatbot projects, we decided to create our own using the Wit.ai model and Spotify API to connect it to its vast library of songs and artists.


### Background

> Since the semester started, we've brainstormed ideas for the project, looked at lecturer recommendations. and done independent research on various topics that interested us. With our experience from our interships, we found ourselves with a very broad spectrum of potential fields to explore, from creating an interacive game to using machine learning for image analysis. As we began to narrow our focus, we noticed a pattern starting to emerge with our favoured project ideas: all of them involved machine learning or user interaction. We continued to narrow our search and founr ourselves more and more drawn to the idea of making a chatbot with sentiment analysis capabilities. We continued to research the topic and what we could do with it and found out about the concept of music therapy; which dictates that music can help affect the mood of an individual. We were fascinated with this concept and wanted to find a way to make use of it in our project. Thus, we decided to create a chatbot which will analyse the sentiments detectable in a users inputs and recommend them music that would affect their mood in a positive manner.

### Achievements

> This project will provide a user with a conversational chatbot created with Wit.ai. Due to the ai chosen, the user can access and interact with the chatbot using the facebook messenger app. The chatbot itself will converse with the user about their likes and interest aswell as how they are feeling during the conversation. At a certain point of the conversation, the chatbot would ask the user if they would like a new song recommendation. The chatbot would recommend a song to the user via a Spotify api which will give it access to Spotify's song library. The song recommendation will be made following a sentiment analisys done by the chatbot's ai.

### Justification

> Our aim is to make this chatbot as accessible as possible. Music is something that everyone can enjoy, and the potential to find more music that can help a person enter the right frame of mind (help them relax and wind down, or psych them up and make them feel exited) would be something everyone can make good use of.

### Programming language(s)

> The Programming languages we plan to use are:

  1. Python/Java for creating the chatbot, the backend, training it and for any machine learning/natural language process using the many libraries the languages provide for these purposes.
  2. Html/CSS/Javascript for the frontend developement of the chatbot UI.
  3. SQL for creating a relational database for our chatbot to use and retrieve its data.

### Programming tools / Tech stack

> We will be using visual studio code for coding our chatbot, both the front end and the backend. We will be using TensorFlow for the natural language procressing part of our chatbot, to analyse the users mood and typing. As for the database, we will be using MongoDB to store song data and user interactions. We will be using the Spotify API to fetch song details and allow the user to be able to go into spotify and listen to the recommonded song. For the frontend of the app, we will be using React to create a UI that would allow users to interact with the chatbot. Then for the backend, we will be using Node.js to handle API requests, manage interactions between the NLP/ML models and to communicate with the database.

### Hardware

> For this project, there will be no non-standard hardware components which will be required.

### Learning Challenges

> The 2 main things that we will have to learn when working on this project is creating natual language processing models and machine learning models. This is something that neither of us have done and will be something that we will have to learn. We will have to learn on how to create these models and how to train our AI chatbot with these models to give the best possible responses and experience for the user.

Another learning challenge that we will come accross is data handling. This is organizing our data into our database and undertsand the patterns and comminalities in the data.

Another learning challenge will be designing the chatbot. We have never designed a chatbot and so we will need to understand the user experience and user interface design rules for chatbots, how to integrate this wth the backend of our application and also how to handle different user intents when they conversate with our chatbot.

### Breakdown of work

> Clearly identify who will undertake which parts of the project.
> Nikita Goryachuk

  1. API development & integration: Developing and using APIs to interact with the front-end, backend, databases and also the Spotify API.
  2. Backend tesing: Testing APIs, database transactions and ensuring that ML and NLP models provide accurate predictions.
  3. Database Management: Setup MongoDB and ensue it works well with the whole system and stores/fetches data correctly.

> Octavian Tiolan

  1. User Interface and experience(UI): Designing and implementing the user interface using React and creating god user interaction experience and intuitive navigation.
  2. Integration with back-end: Ensuse the UI talks effectively wiith the back-end and recieves data from the back-end correctly.
  3. Frontend Testing: Testing the UI to ensure all elements are functioning properly.

>Nikita & Octavian

  1. Machine learning and natural language models: Both will be developing and integrating ML and NLP models for mood analysis and recommendation. Testing and training the models and AI overtime, ensuring continous improvement in the models for better recommendations.
  2. Version Control: We will both be regularly merging and reviewing each other's code to make sure everything is cohesive and works well together.
  3. Documentation: Both will be documenting there respect work regularly.

#### Student 1

> *Student 1 should complete this section.*

#### Student 2

> *Student 2 should complete this section.*

## Example

> Example: Here's how you can include images in markdown documents...

<!-- Basically, just use HTML! -->

<p align="center">
  <img src="./res/cat.png" width="300px">
</p>

