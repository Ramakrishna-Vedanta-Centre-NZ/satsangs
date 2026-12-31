import re,unicodedata
from indic_transliteration import sanscript
MA="""brahmānanda-svarūpiṇi|brahma-śakti-sukha-dāyini|saccit-sukhamaya-rūpiṇi|sṛṣṭi-sthiti-laya-kāriṇi|brahma-sudhāmbudhi-kelini|brahmātmaikya-śubhaṅkari|jīveśvara-bhit-kautuki|agādha-līlā-rūpiṇi|cinmaya-rūpa-vilāsini|bahirantara-sukha-vardhini|jñānānanda-pravarṣiṇi|divya-rasāmṛta-varṣiṇi|mūlādhāra-nivāsini|sahasrāra-śiva-saṅgini|ādye śakti-svarūpiṇi|citi-sukha-dāyini tāriṇi|śubha-mati-dāyini śāṅkari|durgati-durmati-nāśini|mahākāla-hṛdi-nartini|jīva-śivāntara-vartini|jagajjanani jaya-dāyini|taḍillasita-saudāmini|sītārāmā-kāriṇi|kṛṣṇa-rādhikā-rūpiṇi|kamanīyākṛti-dhāriṇi|bhava-sāgara-bhaya-hāriṇi|śānti-saukhya-cira-dāyini|kṣānti-mahāguṇa-varṣiṇi|kānti-varābhaya-dāyini|giri-śāṅkopari-vāsini|harārdha-nārī-rūpiṇi|naṭana-maheśvara-saṅgini|hara-harṣotkari-nartini|sāradeśvarī-ṣoḍaśi|sādhaka-mānasa-śodhini|sarva-subhāgya-prasādhini|guha-gajamukha-jani-dāyini|ekāneka-vibhāgini|hima-giri-nandini lāsini|sarva-carācara-sarjini|sarva-bhavāmaya-vāriṇi|sarva-jagat-traya-sākṣiṇi|nikhilādhīśvari yogini|elā-gandha-sukeśini|cinmaya-sundara-rūpiṇi|paramānanda-taraṅgiṇi|ramya-kānti-cira-dhāriṇi|samasta-suguṇābhūṣaṇi|sadgati-sanmati-dāyini|bhavatāriṇi karuṇeśvari|tripure sundari mohini|brahmāṇḍodara-dhāriṇi|premānanda-pravarṣiṇi|sarva-carācara-pālini|bhuvana-caturdaśa-prasavini|nānā-līlā-kāriṇi|vividha-vibhūti-vidhāriṇi|jñānāloka-pradāyini|viśva-krīḍā-kautuki|viśvādhiṣṭhita-cinmayi|manda-smita-smara-hāriṇi|bhaktānugraha-kāriṇi|yoga-bhoga-vara-dāyini|śānti-sudhā-niḥsyandini|bhrānti-roga-viṣa-hāriṇi|kānti-yoga-sukha-dāyini|vīra-narendra-praharṣiṇi|samādhi-cira-citi-dāyini|vīrya-balābhaya-kāriṇi|tāpa-traya-bhaya-hāriṇi|sarvottuṅga-suvāsini|prasanna-varade bhairavi|havana-japārcana-sādhini|caṇḍāsura-khala-ghātini|sakala-deva-jaya-sādhini|duṣṭa-muṇḍa-vadha-kāriṇi|cāmuṇḍeśvari darpiṇi|māhiṣa-darpa-vināśini|māheśvara-sukha-vardhini|mahiṣāsura-khala-mardini|triguṇa-triloka-trirūpiṇi|nirguṇa-saguṇa-vicitriṇi|kārita-dhyānānandini|darpaṇa-citta-vibhāsini|ceto-darpaṇa-kāśini|nava-nava-rūpa-sudarśini|samasta-lokoddhāriṇi|rāmakṛṣṇa-nava-rūpiṇi|dharma-glāni-vināśini|dharma-sthāpana-kāriṇi|ramya-sahaja-patha-darśini|mātṛ-bhāva-sukha-śodhini|nirmala-bhaktotkarṣiṇi|divyādbhuta-caritārthini|rāmakṛṣṇa-sahadharmiṇi|jayarāmākhya-suvāṭini|mṛga-kesari-vara-vāhini|durga-himācala-nandini|narendra-hṛdaya-nivāsini|lokottara-kṛti-darśini|sundara-rūpa-vikāsini|divya-guṇākara-dhāriṇi|durbala-sabala-sukāriṇi|duḥkha-dainya-bhaya-nāśini|sarva-bhūta-hita-sādhini|samasta-lokābhaya-kari|durgati-nāśini durge|nārāyaṇi jagadādye""".split("|")
def dv(s):
    s=s.replace("-","").replace("’","'").replace("ṁ","ṃ").lower()
    return sanscript.transliterate(s,"iast","devanagari")
def strip(s): return re.sub(r"[^a-z]","",unicodedata.normalize("NFD",s.lower()).encode("ascii","ignore").decode())
def rk():
    from pptx import Presentation
    p=Presentation("/mnt/user-data/uploads/Birthdays of the Trio/Sri Ramakrishna Birthday/Sri Ramakrishna Nama Sankirtana.pptx");d={}
    for i,s in enumerate(p.slides,1):
        for sh in s.shapes:
            if sh.has_text_frame:
                for l in re.split(r"[\n\x0b]",sh.text_frame.text):
                    m=re.match(r"\s*(\d+)\.?\s+(.*)",l)
                    if m: d[int(m[1])]=m[2]
    out=[]
    for k in sorted(d):
        t=unicodedata.normalize("NFC",d[k]).replace("|","").replace("ṛi","ṛ").replace("”","’’").strip()
        t=re.sub(r"[- ]*[Rr]āmakṛ[sṣ]ṇa$","",t);out.append(t)
    return out
if __name__=="__main__":
    # check against slides: identical letters after stripping diacritics
    from pptx import Presentation
    p=Presentation("/mnt/user-data/uploads/Birthdays of the Trio/Maa Sarada Birthday/Maa Naama Sankirtana 2.pptx");d={}
    for s in p.slides:
        for sh in s.shapes:
            if sh.has_text_frame:
                for l in re.split(r"[\n\x0b]",sh.text_frame.text):
                    m=re.match(r"\s*(\d+)\.\s+(.*?) mā",l)
                    if m:d[int(m[1])]=m[2]
    print(len(MA),len(d),[(i,x,d[i]) for i,x in enumerate(MA,1) if strip(x)!=strip(d[i])])
    R=rk();print(len(R))
    for i,x in enumerate(R,1): print(i,x,"|",dv(x))
    print(" ".join(dv(x) for x in MA))
