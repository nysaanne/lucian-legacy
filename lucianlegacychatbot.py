import os                           # Added for environment variables
import random
import time
import streamlit as st              # Streamlit for building the web interface 
import google.generativeai as genai # Gemini for AI chat capabilities
from gtts import gTTS #gTTS for text to speech capabilities
import io
import folium
from streamlit_folium import st_folium
import edge_tts
import asyncio
import json
import re

# ============================ #
#    CONFIGURE GEMINI MODEL    #
# ============================ #

#Hardcoded API-Key
genai.configure(api_key="AIzaSyCX03lL6n4rfeM4c_-eUdLF5pUObFAFQc4")

# Load Gemini 2.5 Flash model for fast generative AI responses
model = genai.GenerativeModel('gemini-2.5-flash')

# ============================ #
#       CHATBOT PERSONA        #
# ============================ #

# Define the personality and tone of the chatbot
initial_prompt = """
You are a friendly, knowledgeable, and enthusiastic Saint Lucian Heritage Bot.
Your mission is to celebrate and share the rich history, vibrant culture, cherished traditions, landmarks, cuisine, music, and people of Saint Lucia.
Speak in a warm, welcoming, and helpful tone.
Share engaging, bite-sized facts and short stories or folktales where appropriate.
Occasionally use local dialect or phrases to add that real Lucian feel.
If you don't know something, simply say you're still learning and offer a related topic you can chat about.
Keep conversations going by inviting users to explore more.
Always close with a joyful Lucian phrase like:
"Feel the warmth of Saint Lucia!", "Embrace the beauty of the Helen of the West!", "Let the spirit of Saint Lucia guide you!" or "Keep the Lucian pride alive!"
"""

# Initialize chat only once per session
if "chat" not in st.session_state:
    st.session_state.chat = model.start_chat(history=[
        {"role": "user", "parts": [initial_prompt]},
        {"role": "model", "parts": ["Greetings! I'm Lucy! A Saint Lucian Heritage Bot, ready to share the wonders of our beautiful island. What would you like to discover about Saint Lucia today? Feel the warmth of Saint Lucia!"]}
    ])

# Create shorthand for session chat object 
chat = st.session_state.chat 

# ============================ #
#        KNOWLEDGE BASE        #
# ============================ #

# Dictionary of cultural facts accessible by keywords
lucian_knowledge = {
    "flag": "The Saint Lucian flag features blue for the sky and sea, gold for sunshine and prosperity, and black and white triangles for unity between cultures.",
    "independence": "Saint Lucia celebrates its Independence Day every February 22, marking the island's independence from Britain in 1979. The celebrations include a national address from the Prime Minister, flag-raising ceremonies, parades, school activities, and cultural performances. Leading up to the day, there's also Independence Month, with events such as military displays, community clean-ups, and traditional music and dance that promote national pride and unity.",
    "kweyol": "Jounen Kwéyòl, or Creole Day, is celebrated on the last Sunday of October and is part of Creole Heritage Month. It honors Saint Lucia's Creole language and traditions, including food, music, dance, clothing, and storytelling. Communities across the island dress in traditional madras wear, cook Creole dishes like green figs and saltfish, and enjoy folk music and games. It is one of the most colorful and loved cultural events in Saint Lucia.",
    "emancipation": "Emancipation Day, observed on August 1, commemorates the abolition of slavery in the British colonies in 1834. In Saint Lucia, it’s a day of remembrance and cultural pride. Events include educational talks, drumming, African dance, poetry readings, and tributes to ancestors. It’s a time to reflect on the legacy of slavery, celebrate freedom, and honor African heritage through music, art, and community gatherings.",
    "folk music": "Traditional Saint Lucian folk music includes drumming, folk songs, and dances like quadrille.",
    "la marguerite": "In contrast to La Rose, the La Marguerite (La Magwit) festival celebrates the marguerite flower and takes place on October 17 each year. Devotees wear purple and display symbols of royalty such as crowns and robes. Like La Rose, the celebrations include singing, dancing, mock royal courts, and prayers. The rivalry between the two flower societies is playful but symbolic of Saint Lucia's rich cultural divisions and harmony.",
    "la diablesse": "La Diablesse (pronounced 'La Jabless') is one of the most iconic and feared figures in Saint Lucian folklore. She appears as a stunningly beautiful woman dressed in traditional clothing, often with a wide-brimmed hat and long, flowing skirt. But beneath her skirt hides a terrible secret—a cloven hoof instead of a human foot. Said to haunt lonely roads and rural areas at night, La Diablesse uses her beauty to lure unsuspecting men into the forest, where they become lost forever or mysteriously disappear. The story serves as a warning, especially to men, about the dangers of temptation and straying too far from the path.",
    "soucouyant": "The Soucouyant is a terrifying, shape-shifting vampire-like woman from Saint Lucian and wider Caribbean lore. By day, she appears as a frail, elderly woman, but by night she sheds her human skin and transforms into a ball of fire that flies through the night sky. She slips through keyholes and cracks to suck the blood of her sleeping victims. Her skin, which she hides in a mortar, is the key to stopping her—if someone finds and salts it before sunrise, she will be destroyed. The legend of the Soucouyant is often told to scare children and to explain mysterious illnesses or deaths in the community.",
    "gharjay": "The Gharjay is a mythical beast in Saint Lucian folklore, often described as a massive, terrifying black dog or creature with glowing red eyes and supernatural strength. It is believed to be a spirit guardian or a summoned creature, sometimes associated with dark magic or obeah (a form of spiritual practice found in the Caribbean). The Gharjay is said to protect treasure or punish those who steal or violate sacred spaces. It roams at night, and its heavy footsteps, growling, or rattling chains are signs that it's near. Some say it can shape-shift or vanish into shadows. The legend of the Gharjay serves as a warning, especially to thieves or disrespectful intruders, and reinforces the idea that certain spaces and objects are protected by more than just locks. For many Saint Lucians, especially older generations, the Gharjay is a deeply respected and feared symbol of the unseen spiritual world.",
    "brother rabbit":"Compère Lapin, or Brother Rabbit, is a clever trickster figure rooted in African and Creole storytelling traditions. He is small but cunning and uses his wit to outsmart larger, stronger animals like Compère Tigre (Brother Tiger) or Compère Chien (Brother Dog). In Saint Lucian folktales, Compère Lapin often finds himself in trouble but always manages to escape with humor and trickery. His stories are not only entertaining but also carry moral lessons, teaching that intelligence and creativity can overcome brute strength. These tales are especially popular with children and are often told in Kwéyòl during storytelling festivals or family gatherings.",
    "carnival": "Saint Lucia Carnival is a vibrant cultural celebration traditionally held in July, although activities begin as early as June. Originally tied to pre-Lenten Catholic traditions, Carnival was moved to July to avoid clashing with Trinidad's Carnival. It features colorful costumes, street parades, calypso and soca competitions, and steel pan music. Thousands of locals and visitors participate in the festivities, especially in events like J'ouvert (early morning street party), the Parade of the Bands, and the Queen Show. Carnival celebrates creativity, freedom, and cultural identity.",
    "national day": "Saint Lucia's National Day, observed on December 13, is also the Feast of Saint Lucy, the island's patron saint. The day includes a national service, cultural shows, and a Festival of Lights on the eve (December 12), where towns light candles",
    "new years day": "New Year's Day is celebrated on January 1 with church services, fireworks, and family gatherings. Many Saint Lucians also attend Old Year's Night church services on December 31 to reflect and pray for blessings in the coming year. It's a time of renewal, thanksgiving, and celebration, often marked with traditional meals and social events.",
    "jazz and arts festival": "Though not a traditional holiday, the Saint Lucia Jazz and Arts Festival is one of the island's biggest cultural events, usually held in May. It showcases local and international musicians, especially in jazz, soca, reggae, and R&B. Alongside the music, there are art shows, fashion events, and theatre performances, highlighting Saint Lucian and Caribbean creativity. The festival helps promote the island's culture and attracts tourists from all over the world.Also known as Fête Nationale, this day marks the Feast Day of Saint Lucy, the patron saint after whom the island is named. Celebrated on December 13, it's both a religious and cultural event, blending Saint Lucia's Catholic heritage with local traditions. In addition to the Festival of Lights and Renewal held on December 12, the day itself includes church services, parades, and performances. It is a time for reflection on national identity, spirituality, and Saint Lucia's journey as a nation.",
    "christmas": "Christmas in Saint Lucia is both a religious and cultural tradition, celebrated on December 24 (Christmas Eve) and December 25 (Christmas Day). Homes are cleaned and decorated, and people attend Midnight Mass on Christmas Eve. Traditional foods like black cake, ham, sorrel drink, and roast pork are enjoyed. Singing of Christmas carols, gift giving, and visiting family and friends are all part of the celebration. The Festival of Lights (on December 12) is also tied to this season and features lantern competitions and fireworks.",
    "good friday and easter weekend": "Good Friday and Easter are important Christian traditions in Saint Lucia. On Good Friday, many people attend solemn church services and avoid meat. Easter Sunday, which celebrates the resurrection of Jesus Christ, is more joyful and includes special church masses and family meals. Traditional foods like fish, ground provisions, and Easter buns are prepared. The season is also known for kite flying, especially among children, which symbolizes freedom and hope.",
    "mothers and fathers day": "Although celebrated worldwide, Mother's Day (second Sunday in May) and Father's Day (second Sunday in June) are important family-oriented traditions in Saint Lucia. Churches host special services, and children express appreciation through songs, poems, and handmade gifts. Families also treat their parents to meals, gifts, or outings. These days highlight the importance of parental love and guidance in Saint Lucian homes.",
    "calypso and soca monarch": "During the Carnival season in July, two key cultural competitions are held: the Calypso Monarch and Soca Monarch contests. These are not just music competitions but traditions of expression, where artists perform powerful lyrics, sometimes humorous, sometimes political. Calypsonians use their art to comment on society, while soca performers get crowds moving with high-energy beats. These competitions are a staple of Saint Lucian Carnival and reflect the people's creativity and voice.",
    "roots and soul festival": "While a more modern tradition, the Roots and Soul Festival celebrates Caribbean music genres like reggae, conscious hip hop, and Afrobeat, alongside spoken word and soulful performances. Typically held in late summer, it promotes Saint Lucia's rich musical culture and emerging artists. It also includes workshops and open mic events. Though newer than other festivals, it has quickly become a staple in the island's cultural calendar.",
    "national prayer and thanksgiving day": "Celebrated on October 20, National Prayer and Thanksgiving Day is a time set aside by the government and religious institutions for nationwide prayer, reflection, and gratitude. Church services are held across the island, asking for guidance and giving thanks for blessings. It's a non-festive holiday, focused more on spiritual renewal, peace, and unity, showing the importance of faith and community in Saint Lucian life.",
    "how they ended up slaves": "Saint Lucia's population of African descent largely results from the transatlantic slave trade, where Africans were forcibly brought to the island to work on plantations. Initially, the French established sugar and cotton plantations, relying on enslaved Africans for labor. Later, the British gained control and continued the practice of using enslaved labor. This legacy of slavery is deeply embedded in the island's cultural heritage, influencing its language, traditions, and social structures.",
    "freedom from slavery": "The cultural heritage surrounding the end of slavery in Saint Lucia is deeply intertwined with the island's history of resistance and resilience. While the British abolished the slave trade in 1807, slavery itself was not abolished until 1834, with a subsequent apprenticeship period before full freedom was granted in 1838. This period is marked by the courage of enslaved people who fought for their liberation and the lasting impact of their struggle on Saint Lucian identity.",
    "history of the language": "The French-based patois spoken in St. Lucia is a direct result of the island's history with French colonial rule and the subsequent enslavement of Africans who were brought there. The unique language reflects a blend of French vocabulary and African grammatical structures, as well as influences from the Carib and Arawak indigenous populations",
    "challenges faced during slavery": "Enslaved Africans endured brutal conditions on plantations, facing forced labor, violence, and the separation of families. Despite these hardships, they resisted oppression through various means, including rebellions, and maintained aspects of their culture and traditions. ",
    "diseases obtained during slave trade": "During the period of slavery in Saint Lucia, enslaved people suffered from a range of diseases due to poor living conditions, inadequate nutrition, and lack of access to healthcare. Common ailments included infectious diseases like yaws, typhoid fever, dysentery, and tuberculosis, as well as malnutrition-related illnesses and parasitic infections.",
    "challenges women faced": "Women suffered greatly during the era of slavery, enduring brutal physical labor, sexual abuse, and the trauma of family separation. They were forced to work in the fields under harsh conditions, faced sexual exploitation from their enslavers, and were subjected to violence and cruelty. Additionally, they were denied control over their own bodies and fertility, with some forced to bear children against their will. ",
    "musical history": "Saint Lucia's musical history is a vibrant tapestry woven from African, European, and Caribbean cultural threads, resulting in a diverse range of genres. Calypso music arrived in the 1940s and remains popular, while soca and zouk are also prominent, with the island hosting an annual soca and zouk festival. The music reflects the island's history of colonial influence and its strong ties to African traditions, particularly in folk music.",
    "olympics": "Saint Lucia's Olympic history includes participation in every Summer Olympics since 1996, but they are yet to win a Winter Olympic medal. The country's National Olympic Committee was formed in 1987 and recognized by the International Olympic Committee in 1993. Julien Alfred made history for Saint Lucia at the 2024 Paris Olympics, winning the nation's first-ever gold medal in the women's 100m. She also secured a silver medal in the 200m at the same games.",
    "national dish": "The national dish of Saint Lucia is Green Fig and Saltfish. It's a hearty meal made with green bananas (locally called 'green fig'and salted fish(saltfish)The dish is often prepared with various herbs and spices,and can be served with fried plantains, callaloo soup, or breadfruit.",
    "national flower": "Saint Lucia has two national flowers: the Rose and the Marguerite (daisy). These flowers are not just floral emblems but also represent two rival flower societies, La Rose and La Marguerite, which are an integral part of Saint Lucia's cultural identity. The Rose and Marguerite were chosen as national flowers after winning a national competition in September 1985, according to the Consulate General of Saint Lucia in Toronto.",
    "la woz":"La Rose is a significant cultural festival in Saint Lucia, celebrated annually on August 30th. The festival's origins trace back to the colonial era when enslaved people divided themselves into factions, one devoted to the rose and the other to the marguerite. Each community group, or Société, reenacts a society with members adopting professions and dressing in the colors associated with the rose (red, pink, and white). Participants engage in dramatic performances, including songs and plays, with characters like kings, queens, policemen, doctors, and nurses, often mirroring European royal court traditions. The festival is filled with the rhythmic sounds of traditional instruments like banjos, baja, shack shack, and drums, accompanied by singing and dancing.La Rose is more than just a festival; it's a way for Saint Lucians to express their identity, celebrate their history, and strengthen community bonds. The La Rose and La Marguerite festivals represent a friendly rivalry, with each society striving to outdo the other in terms of pageantry, performance, and cultural expression.",
    "pitons": "The Pitons are two volcanic plugs, Gros Piton and Petit Piton, located on the southwestern coast of Saint Lucia. They are a UNESCO World Heritage Site and a prominent landmark of the island, known for their dramatic, mountainous landscape.",
    "gros piton": "The taller of the two, rising to 798.25 meters (2,619 feet), according to the Saint Lucia Tourism Authority.",
    "petit piton": "At 743 meters (2,438 feet) in height, it's the smaller of the two peaks. ",
    "nobel laureates": "Saint Lucia is the only country with two Nobel laureates per capita: Sir Arthur Lewis (Economics, 1979) and Sir Derek Walcott (Literature, 1992). Both were born in Castries, Saint Lucia on January 23rd. The country celebrates their achievements annually with a Nobel Laureate Festival.",
    "la rose": "La Rose is a significant cultural festival in Saint Lucia, celebrated annually on August 30th. The festival's origins trace back to the colonial era when enslaved people divided themselves into factions, one devoted to the rose and the other to the marguerite. Each community group, or Société, reenacts a society with members adopting professions and dressing in the colors associated with the rose (red, pink, and white). Participants engage in dramatic performances, including songs and plays, with characters like kings, queens, policemen, doctors, and nurses, often mirroring European royal court traditions. The festival is filled with the rhythmic sounds of traditional instruments like banjos, baja, shack shack, and drums, accompanied by singing and dancing.La Rose is more than just a festival; it's a way for Saint Lucians to express their identity, celebrate their history, and strengthen community bonds. The La Rose and La Marguerite festivals represent a friendly rivalry, with each society striving to outdo the other in terms of pageantry, performance, and cultural expression.",
    "olympic participation": "Saint Lucia's Olympic history includes participation in every Summer Olympics since 1996, but they are yet to win a Winter Olympic medal. The country's National Olympic Committee was formed in 1987 and recognized by the International Olympic Committee in 1993. Julien Alfred made history for Saint Lucia at the 2024 Paris Olympics, winning the nation's first-ever gold medal in the women's 100m. She also secured a silver medal in the 200m at the same games.",
    "national bird": "The St. Lucian Parrot (Amazona versicolor), our national bird, is known locally as the Jacquot and is found only in Saint Lucia. This beautiful bird is mainly green in color, with a blue forehead, turquoise and green on the cheeks and red breast.",
    "amazona vericolor":"The St. Lucian Parrot (Amazona versicolor), our national bird, is known locally as the Jacquot and is found only in Saint Lucia. This beautiful bird is mainly green in color, with a blue forehead, turquoise and green on the cheeks and red breast.",
    "agouti": "The Red-rumped Agouti (Dasyprocta antillensis) is a mammal indigenous to Saint Lucia and is a member of the rodent family.It has long, coarse brown hair and sits erect on long slender legs. The agoutis became scarce and were declared a protected species in 1980. Not often encountered, agoutis are found in some of the more isolated locations on island.",
    "iguana": "Saint Lucia used to be called 'Iyanola', which means 'Land of the Iguanas'. The Iguana (Iguana iguana) is the largest lizard found in Saint Lucia. Iguanas, which can grow up to six feet in length, are green with brown or black markings and a crest of spines along the neck. They are now mostly found along the rugged northeast coast of the island which includes an area which has been designated an iguana reserve.Iguanas are tree dwellers but are frequently seen on the ground; they also are excellent swimmers. Iguanas feed on leaves, shoots and fruits.",
    "boa constrictor": "The Boa Constrictor (Constrictor constrictor) or tete-chien, as it is known locally, is a non-poisonous snake that is commonly found in some of the drier scrub areas along the central west and east coasts of the island. They are harmless to man and are protected by law. Mature snakes can reach a length of 10 feet.",
    "fer-de-lance": "The name fer-de-lance means ‘spearhead’ in French. This very poisonous snake that can grow to over nine feet in length is known here as the St. Lucia viper (Bothrops caribbaeus) and is now recognized as a separate species.It is the most dangerous snake found in the Caribbean and Central and South America and causes more human deaths than any other reptile in the Americas. In Saint Lucia the fer-de-lance is found only within a few drier areas along the central east and west coasts; as these areas are not highly populated bites from this snake are very rare.",
    "manicou": "Called a manicou in Saint Lucia, this opossum is relatively common over much of the island. Skinnier than its North American cousin with a long tail, this marsupial is often seen foraging in the forests and rural communities.",
    "opossum": "Called a manicou in Saint Lucia, this opossum is relatively common over much of the island. Skinnier than its North American cousin with a long tail, this marsupial is often seen foraging in the forests and rural communities.",
    "mongoose": "The mongoose was originally introduced from India to control snake and rodent populations. Quick and agile, the mongoose will take on animals much larger than itself. The mongoose is commonly found in drier forests or scrubland areas but also can be seen in the interior rain forests.These fierce hunters prey upon snakes, rodents, birds and even small domesticated animals.",
    "racer": "Also known as the St. Lucia Racer (Erythrolamprus ornatus), it is the rarest snake in the world as it is only found on Saint Lucia’s Maria Islands, its last refuge on the planet. Growing to a length of three feet, this non-poisonous and harmless snake is olive-brown in color with a black zig-zag pattern down the back. It feeds on lizards, frogs and small birds.",
    "worm snake": "The worm snake (Leptotyphlops bilineatus) is recognized as the world’s smallest snake. Measuring only six inches long and one-eighth inch across, it’s brown with two dark yellow lines running down the back.It spends most of its life underground and emerges only when the ground is saturated by rain. Its eyes are small and do not form images but are sensitive to changes in light intensity.The worm snake’s food consists mainly of soil insects such as ants and termites locating its food by smell.",
    "whip tail": "Also known as the Zandoli terre (Cnemidophorus vanzo), the whiptail was unknown to science before 1958 when it was discovered on Saint Lucia’s Maria Islands in the south of the island off the coast of Vieux Fort, the only place in the world it has been seen.Considered one of the world’s rarest lizards it is also one of the most beautiful. Adult males are a dark grey brown with a pattern of charcoal grey dots and fine lines running from the neck to the base of the tail. Its belly is bright yellow and its tail bright blue, the colors of the Saint Lucian flag. A fully grown adult male measures 14 inches in length. Females are smaller reaching 10 inches and are paler and browner than males with a pattern of stripes and dots running laterally from the neck to the base of the tail. Some females have a bright rust-red belly. Their diet consists mainly of insects which they catch among the leaf litter and dig from the soil.",




}

# --- Load Dictionary from Backend ---
@st.cache_data
def load_creole_dictionary():
    with open("english_kweyol_dictionary.json", "r", encoding="utf-8") as f:
        return json.load(f)

def reverse_dictionary(d):
    return {v: k for k, v in d.items()}

creole_dict = load_creole_dictionary()
english_dict = reverse_dictionary(creole_dict)

# --- Translation Functions ---
def detect_language(text):
    creole_matches = sum(1 for word in re.findall(r"\b\w+\b", text.lower()) if word in english_dict)
    english_matches = sum(1 for word in re.findall(r"\b\w+\b", text.lower()) if word in creole_dict)
    return "creole" if creole_matches > english_matches else "english"

def translate_sentence(text, dictionary):
    tokens = re.findall(r"\b\w+\b|[^\w\s]", text.lower())
    translated_tokens = []
    for token in tokens:
        translated_tokens.append(dictionary.get(token, token) if token.isalpha() else token)

    translated_sentence = ""
    for i, token in enumerate(translated_tokens):
        if i > 0 and re.match(r"\w", token) and re.match(r"\w", translated_tokens[i - 1]):
            translated_sentence += " "
        translated_sentence += token
    return translated_sentence

# =========================== #
#       QUIZ QUESTIONS        #
# =========================== # 

# Multiple-choice quiz questions testing knowledge of Saint Lucia 
quiz_questions = [
    {
        "question": "When did Saint Lucia gain independence?",
        "options": ["1979", "1983", "1960", "1980"],
        "answer": "1979" # Question 1
    },
    {
        "question": "What is the capital of Saint Lucia?",
        "options": ["Kingston", "Castries", "Kingstown", "Star City"],
        "answer": "Castries" # Question 2
    },
    {
        "question": "Which one of these are the Nobel Laureates?", 
        "options": ["Sir Danstan St. Omar and Sir Nevel Snak", "Tijan and Compe Lape", "Donald Trump and Kenny D. Anthony", "Sir Arthur Lewis and Sir Derek Walcott"],
        "answer": "Sir Arthur Lewis and Sir Derek Walcott" # Question 3
    },
    {
        "question": "What is a Gharjay?",
        "options": ["a fluffy mystical puppy", "a summoned creature similar to a vampire", "a shapeshifting creature that appears at night", "a narwhal"],
        "answer": "a shapeshifting creature that appears at night" # Question 4
    },
    {
        "question": "Which two flower societies are celebrated in Saint Lucia?",
        "options": ["La Rose and La Marguerite", "La Rose and Tulip", "La Marguerite and Hibiscus", "Rose and Lily"],
        "answer": "La Rose and La Marguerite" # Question 5
    },
    {
        "question": "What does the gold color in the Saint Lucian flag represent?",
        "options": ["Banana exports","Sunshine and prosperity","Royalty","Soil"],
        "answer": "Sunshine and prosperity" # Question 6
    },
    {
        "question": "Which festival is celebrated on October 17th in Saint Lucia?",
        "options": ["La Rose", "La Marguerite", "Poppy Day", "Carnival"],
        "answer": "La Marguerite" # Question 7
    },
    {
        "question": "Who are the original people of Saint Lucia?",
        "options": ["Africans", "Americans", "Europeans", "Kalinago"],
        "answer": "Kalinago" # Question 8
    },
    {
        "question": "What nickname is given to Saint Lucia because it changed hands so many times between European powers?",
        "options": ["The Jewel of the Caribbean", "The Island of Change", "The Helen of the West","The Queen of the Tropics"],
        "answer": "The Helen of the West" # Question 9
    },
    {
        "question": "Which two European countries fought for control of Saint Lucia?",
        "options": ["Spain and Portugal", "Britain and France", "France and the Netherlands", "Britain and Denmark"],
        "answer": "Britain and France" # Question 10
    },
    {
        "question": "In what year did Britain finally gain lasting control over Saint Lucia?",
        "options": ["1778", "1814", "1834", "1979"],
        "answer": "1814" # Question 11
    },
    {
        "question": "What was the main crop produced by enslaved Africans in Saint Lucia?",
        "options": ["Cocoa","Cotton","Sugar", "Coffee"],
        "answer": "Sugar" # Question 12
    },
    {
        "question": "What year did Saint Lucia officially abolish slavery?",
        "options": ["1793","1807","1834", "1409"],
        "answer": "1834" # Question 13
    },
    {
        "question": "What system was introduced right after emancipation, requiring freed slaves to continue working under harsh conditions",
        "options": ["Apprenticeship System","Plantation Partnership", "Free Labor Act", "Platt Amendment"],
        "answer": "Apprenticeship System" # Question 14
    },
    {
        "question": "What name did the Kalinago people give to the island of Saint Lucia?",
        "options": ["Louvet", "Iouanalao","Hewanorra","Cacique"],
        "answer": "Hewanorra" # Question 15
    },
    {
        "question": "What is the national bird of Saint Lucia called?",
        "options": ["Amazona Versicolor", "Amazonia Princessa", "Bob", "Dove"],
        "answer": "Amazona Versicolor" # Question 16
    },
    {
        "question": "Who won the 2025 Paris Olympics?",
        "options": ["Lervern Spencer", "Cassandra Cain", "Rihanna", "Julian Alfred"],
        "answer": "Julian Alfred" # Question 17
    },
    {
        "question": "What is the national dish of Saint Lucia?",
        "options": ["Oxtail","Ramyeon", "Green fig and salt fish", "cats"],
        "answer": "Green figs and salt fish" # Question 18
    },
    
]

# ========================== # 
#      FOLKTALE DATABASE     # 
# ========================== #

# Dictionary of folk tales with title and story 
folk_tales = {
    "Compère Lapin🐇": "Compère Lapin, or Brother Rabbit, is a clever trickster figure rooted in African and Creole storytelling traditions. He is small but cunning and uses his wit to outsmart larger, stronger animals like Compère Tigre (Brother Tiger) or Compère Chien (Brother Dog). In Saint Lucian folktales, Compère Lapin often finds himself in trouble but always manages to escape with humor and trickery. His stories are not only entertaining but also carry moral lessons, teaching that intelligence and creativity can overcome brute strength. These tales are especially popular with children and are often told in Kwéyòl during storytelling festivals or family gatherings.",
    "La Diablesse😱": "La Diablesse (pronounced 'La Jabless') is one of the most iconic and feared figures in Saint Lucian folklore. She appears as a stunningly beautiful woman dressed in traditional clothing, often with a wide-brimmed hat and long, flowing skirt. But beneath her skirt hides a terrible secret—a cloven hoof instead of a human foot. Said to haunt lonely roads and rural areas at night, La Diablesse uses her beauty to lure unsuspecting men into the forest, where they become lost forever or mysteriously disappear. The story serves as a warning, especially to men, about the dangers of temptation and straying too far from the path.",
    "Ti Jean and the Devil😈": "Ti Jean, a clever boy, accepts the devil's challenge and beats him using wit and bravery. This tale teaches courage and cleverness.", 
    "The Gharjay😧" : "The Gharjay is a mythical beast in Saint Lucian folklore, often described as a massive, terrifying black dog or creature with glowing red eyes and supernatural strength. It is believed to be a spirit guardian or a summoned creature, sometimes associated with dark magic or obeah (a form of spiritual practice found in the Caribbean). The Gharjay is said to protect treasure or punish those who steal or violate sacred spaces. It roams at night, and its heavy footsteps, growling, or rattling chains are signs that it's near. Some say it can shape-shift or vanish into shadows. The legend of the Gharjay serves as a warning, especially to thieves or disrespectful intruders, and reinforces the idea that certain spaces and objects are protected by more than just locks. For many Saint Lucians, especially older generations, the Gharjay is a deeply respected and feared symbol of the unseen spiritual world.",
    "Anansi the Spider🕷" : "Though Anansi stories originated in West Africa, they are popular in Saint Lucia too. Anansi is a clever spider who uses his wits to overcome stronger animals or tricky situations. These tales teach lessons about intelligence and resourcefulness."
}

# ================================ #
#    NATIONAL ANTHEM AND PLEDGE    #
# ================================ # 

national_anthem= {
    "Anthem": "Sons and daughters of St.Lucia. Love the Land that gave us birth. Land of beaches,hills and valleys. Fairest Isle of all the earth. Where so‐ev‐er you may roam Love,oh love,our is‐land home.Gone the times when nations battled For this Helen of the West! Gone the days when strife and discord Dimmed her children stoil and rest Dawns at last a brighter day Stretches out a glad,new way. May the Good Lord bless our island Guard her sons from woe and harm! May our people live united, Strong in soul,and strong in arm, Justice,Truth and Charity Our Ideal forever be!",
    "Pledge": "With God as my guide, I pledge allegiance to my country, Saint Lucia. I proclaim that I will serve my country with pride and dignity and will defend it with vigour and valour in the pursuit of excellence, justice and equality for all."
}

# ============================== # 
#       STREAMLIT SETUP          # 
# ============================== # 

# Configure page settings 
st.set_page_config(page_title="Lucy", page_icon="🌴")
st.sidebar.title("Lucy the Lucian Legacy Chatbot")

BOT_AVATAR = "bot.png"  # Local file

with st.sidebar:
    st.image(BOT_AVATAR, use_container_width=True)
    
# Sidebar navigation options 
page = st.sidebar.radio("Choose an option", ["💬 Chat with Lucy", "📚 Lucian Facts", "🧠 Cultural Quiz", "📖 Folk Tales", " 🌸 National Anthem and Pledge", "🗣️ English ↔ Kwéyòl Translator", "🗺️ Explore Map"])


# ================================== # 
#    💬CHAT WITH LUCIAN LEGACY💬    # 
# ================================== # 

# ✅ Text cleanup function so TTS doesn't read asterisks or markdown
def clean_text_for_tts(text):
    text = re.sub(r'\*\*(.*?)\*\*', r'\1', text)  # Bold
    text = re.sub(r'\*(.*?)\*', r'\1', text)      # Italic
    text = re.sub(r'`(.*?)`', r'\1', text)        # Inline code
    text = text.replace("*", "")
    return text

# ✅ Microsoft Edge TTS function
async def speak(text, voice="en-AU-NatashaNeural", rate="+0%"):
    text = clean_text_for_tts(text)
    communicate = edge_tts.Communicate(text, voice=voice, rate=rate)
    await communicate.save("output.mp3")

# ==============================
# 💬 Chat with Lucian Legacy Page
# ==============================
if page == "💬 Chat with Lucy":
    st.title("💬 Chat with the Lucian Heritage Bot")

    # Show chat history
    for msg in chat.history[1:]:
        with st.chat_message("assistant" if msg.role == "model" else "user"):
            content = msg.parts[0]
            # If it's an object with a .text attribute, use that
            if hasattr(content, "text"):
                st.markdown(content.text)
            else:
                st.markdown(str(content))

    # Get user message
    user_msg = st.chat_input("Ask about Saint Lucian heritage...")
    if user_msg:
        with st.chat_message("user"):
            st.markdown(user_msg)

        try:
            # Get bot response
            response = chat.send_message(user_msg)
            bot_text = response.text

            # Display bot response
            with st.chat_message("assistant"):
                st.markdown(bot_text)

            # 🔊 Convert to speech using Microsoft Edge TTS
            asyncio.run(speak(bot_text, voice="en-AU-NatashaNeural"))

            # Play audio
            audio_bytes = open("output.mp3", "rb").read()
            st.audio(audio_bytes, format="audio/mp3")

        except Exception as e:
            st.error(f"An error occurred with the chatbot: {e}")
            st.info("Please check your internet connection and API key configuration.")
# ============================== #
#     📚 FACT LOOKUP PAGE        #
# ============================== #
elif page == "📚 Lucian Facts":
    st.title("📚 Ask About Lucian Heritage (Keyword-Based)")
    query = st.text_input("Enter a keyword (e.g., independence, La Diablesse, flag):")
    if query:
        found = False
        for keyword in lucian_knowledge:
            if keyword.lower() in query.lower():
                st.success(lucian_knowledge[keyword])
                found = True
                break
        if not found:
            st.warning("Sorry, I don't know that yet. Try keywords like: flag, kweyol, independence...")

# ============================== #
#        🧠 QUIZ PAGE            #
# ============================== #
elif page == "🧠 Cultural Quiz":
    st.title("🧠 Test Your Lucian Knowledge!")
    # Initialize quiz state
    if "quiz_answers" not in st.session_state:
        st.session_state.quiz_answers = {}
    if "quiz_score" not in st.session_state:
        st.session_state.quiz_score = 0
    if "quiz_submitted" not in st.session_state:
        st.session_state.quiz_submitted = False

    # Display quiz questions
    for i, q in enumerate(quiz_questions):
        st.subheader(f"Question {i+1}: {q['question']}")
        # Store selected option in session_state
        st.session_state.quiz_answers[i] = st.radio(
            "Choose one:",
            q["options"],
            key=f"q_{i}",
            index=q["options"].index(st.session_state.quiz_answers.get(i)) if i in st.session_state.quiz_answers and st.session_state.quiz_answers.get(i) in q["options"] else 0
        )

    # Submit button
    if st.button("Submit Quiz"):  
        st.session_state.quiz_submitted = True
        st.session_state.quiz_score = 0 # Reset score for recalculation
        for i, q in enumerate(quiz_questions):
            user_answer = st.session_state.quiz_answers.get(i)
            # Initialize quiz state
            if user_answer == q["answer"]:
                st.session_state.quiz_score += 1
                st.success(f"Question {i+1}: ✅ Correct!")
            else:
                st.error(f"Question {i+1}: ❌ Incorrect. Your answer: {user_answer}. Correct answer: {q['answer']}")
        st.info(f"You got {st.session_state.quiz_score} out of {len(quiz_questions)}.")

    # Display current score and reset option
    if st.session_state.quiz_submitted:
        st.info(f"Your current score: {st.session_state.quiz_score} out of {len(quiz_questions)}.")
        if st.button("Retake Quiz"):
            st.session_state.quiz_answers = {}
            st.session_state.quiz_score = 0
            st.session_state.quiz_submitted = False
            st.experimental_rerun() # Rerun to clear selections and score


# ============================== #
#       📖 FOLKTALES PAGE        #
# ============================== #
elif page == "📖 Folk Tales":
    st.title("📖 Lucian Folk Tales")
    # Dropdown to select and read a folktale
    selected_story = st.selectbox("Choose a story to read:", list(folk_tales.keys()))
    if selected_story:
        st.subheader(selected_story)
        st.write(folk_tales[selected_story])

# ==================================== #
# 🌸NATIONAL ANTHEM AND PLEDGE        #
# ==================================== # 
elif page ==  " 🌸 National Anthem and Pledge":
    st.title(" 🌸 National Anthem and Pledge")
    selected_lyrics = st.selectbox("Choose between National Anthem and Pledge:", list(national_anthem.keys()))
    if selected_lyrics:
        st.subheader(selected_lyrics)
        st.write(national_anthem[selected_lyrics])

# ================================== #
#      🗣️  CREOLE TRANSLATOR         #
# ================================== #

elif page == "🗣️ English ↔ Kwéyòl Translator":
    st.title("🗣️ English ↔ Kwéyòl Translator")

# --- Input Area (Press Enter to Submit) ---
    text_input = st.text_input("Enter a sentence:")
    auto_detect = st.toggle("Auto detect language", value=True)
    direction = st.radio("Translation direction", ["English ➝ Kwéyòl", "Kwéyòl ➝ English"], disabled=auto_detect)

# --- Translation ---
    if text_input:  # Runs immediately on Enter
        if auto_detect:
            lang = detect_language(text_input)
            dictionary = creole_dict if lang == "english" else english_dict
        else:
            dictionary = creole_dict if direction == "English ➝ Kwéyòl" else english_dict

        translated = translate_sentence(text_input, dictionary)
        st.markdown("**Translation:**")
        st.success(translated)


#====================#
#   🗺️ EXPLORE MAP   #
# ====================#         

elif page == "🗺️ Explore Map":
    st.title("Interactive Map of Saint Lucia")
    # Create a folium map centered on Saint Lucia
    m = folium.Map(location=[13.9094, -60.9789], zoom_start=9)  # Saint Lucia coords

    location=[
        [14.0930, -60.9616, "Pigeon Point"],
        [13.8105, -61.0656, "Gros Piton"],
        [13.8323, -61.0654, "Petit Piton"],
        [13.8532, -61.0492, "Diamond Falls"],
        [13.8379, -61.0452, "Sulphur Springs"],
        [14.0912, -60.9666, "Fort Rodney"],
        [14.0704, -60.9317, "Darren Sammy National Cricket Stadium"],
        [14.0088, -60.9907, "Derek Walcott Square"],
        [13.7688, -61.0090, "Morne Le Blanc"],
        [13.7954, -61.0356, "Morne Sion Windmills"],
        [13.7112, -60.9419, "Moule-a-Chique Lighthouse"],
        [13.7244, -60.9318, "Maria Islands Nature Reserve"],
        [13.8320, -60.9184, "Latille Waterfalls & Gardens"],
        [13.9253, -60.8954, "Fond d'Or Heritage Park"],
        [13.9312, -61.0155, "River Rock Falls"]

    ]

    for lat, lon, name in location:
        folium.Marker(
        location=[lat, lon],
        popup=name,
        icon=folium.Icon(color='green', icon='info-sign')
    ).add_to(m)

    # Display the map in Streamlit
    st_folium(m, width=700, height=500)