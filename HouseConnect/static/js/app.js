(() => {
  const body = document.body;
  const translations = {
    'Add a house': 'Ongeza nyumba',
    'Add a room': 'Ongeza chumba',
    'Add a room to': 'Ongeza chumba kwenye',
    'Add exterior photo': 'Ongeza picha ya nje',
    'Add room photo': 'Ongeza picha ya chumba',
    'Address': 'Anwani',
    'Apartment': 'Fleti',
    'Account type': 'Aina ya akaunti',
    'Available': 'Kinapatikana',
    'Category': 'Aina',
    'Caption': 'Maelezo ya picha',
    'Change language': 'Badili lugha',
    'Confirmed': 'Imethibitishwa',
    'Complete': 'Umekamilika',
    'Details': 'Maelezo',
    'Details will be confirmed by the owner.': 'Maelezo yatathibitishwa na mwenye nyumba.',
    'Distance from road': 'Umbali kutoka barabarani',
    'Double room': 'Chumba cha watu wawili',
    'Electricity bill': 'Bili ya umeme',
    'Enter a number.': 'Weka namba sahihi.',
    'Enter a whole number.': 'Weka namba kamili.',
    'Ensure this value is less than or equal to 90.': 'Thamani hii isiwe zaidi ya 90.',
    'Ensure this value is less than or equal to 180.': 'Thamani hii isiwe zaidi ya 180.',
    'Ensure this value is greater than or equal to -90.': 'Thamani hii isiwe chini ya -90.',
    'Ensure this value is greater than or equal to -180.': 'Thamani hii isiwe chini ya -180.',
    'Ensure that there are no more than 6 decimal places.': 'Tumia namba zisizozidi tarakimu 6 baada ya nukta.',
    'Example: 300 m from Morogoro Road': 'Mfano: mita 300 kutoka Barabara ya Morogoro',
    'Find a home': 'Tafuta nyumba',
    'From': 'Kuanzia',
    'Full name': 'Jina kamili',
    'Google Maps latitude (required)': 'Latitudo ya Google Maps (inahitajika)',
    'Google Maps longitude (required)': 'Longitudo ya Google Maps (inahitajika)',
    'House rules and terms': 'Kanuni na masharti ya nyumba',
    'Renter responsibilities — do': 'Wajibu wa mpangaji — afanye',
    "Renter restrictions — don't": 'Mambo yasiyoruhusiwa kwa mpangaji',
    'Owner responsibilities — do': 'Wajibu wa mwenye nyumba — afanye',
    "Owner restrictions — don't": 'Mambo yasiyoruhusiwa kwa mwenye nyumba',
    'Enter the official or physical house number. Each registered house must have a unique number.': 'Weka namba rasmi au ya eneo ya nyumba. Kila nyumba iliyosajiliwa lazima iwe na namba ya kipekee.',
    'Copy the first coordinate shown for the exact house location in Google Maps.': 'Nakili kiratibu cha kwanza kinachoonyeshwa kwa eneo halisi la nyumba kwenye Google Maps.',
    'Copy the second coordinate shown for the exact house location in Google Maps.': 'Nakili kiratibu cha pili kinachoonyeshwa kwa eneo halisi la nyumba kwenye Google Maps.',
    'House number': 'Namba ya nyumba',
    'House number (required)': 'Namba ya nyumba (inahitajika)',
    'House owner — listing a house': 'Mwenye nyumba — anasajili nyumba',
    'House photo': 'Picha ya nyumba',
    'House with this House number already exists.': 'Namba hii ya nyumba imesajiliwa tayari.',
    'House title': 'Jina la nyumba',
    'Held': 'Kimeshikiliwa',
    'Held — waiting for owner': 'Kimeshikiliwa — kinasubiri mwenye nyumba',
    'Issued — waiting for renter signature': 'Umetolewa — unasubiri saini ya mpangaji',
    'Signed — waiting for owner review': 'Umesainiwa — unasubiri ukaguzi wa mwenye nyumba',
    'Image': 'Picha',
    'Location': 'Eneo',
    'Master room': 'Chumba kikubwa',
    'Monthly price': 'Kodi ya mwezi',
    'Negotiated monthly rent (TSh)': 'Kodi ya mwezi iliyokubaliwa (TSh)',
    'Deposit amount (TSh)': 'Kiasi cha amana (TSh)',
    'Move-in date': 'Tarehe ya kuhamia',
    'Lease duration': 'Muda wa upangaji',
    'Monthly payment due day': 'Siku ya malipo ya kila mwezi',
    'Ensure this value is less than or equal to 31.': 'Thamani hii isiwe zaidi ya 31.',
    'Ensure this value is greater than or equal to 1.': 'Thamani hii isiwe chini ya 1.',
    'Enter a valid date.': 'Weka tarehe sahihi.',
    'For example: 12 months or month-to-month.': 'Kwa mfano: miezi 12 au kulipa kila mwezi.',
    'Enter a day of the month from 1 to 31.': 'Weka siku ya mwezi kati ya 1 na 31.',
    'Signed contract PDF': 'PDF ya mkataba uliosainiwa',
    'Not listed': 'Haijawekwa',
    'Occupied': 'Kimepangishwa',
    'Other contribution': 'Mchango mwingine',
    'Owner name': 'Jina la mwenye nyumba',
    'Owner phone': 'Simu ya mwenye nyumba',
    'Password': 'Nenosiri',
    'Password must have at least 6 characters.': 'Nenosiri lazima liwe na angalau herufi 6.',
    'Phone number': 'Namba ya simu',
    'HouseConnect': 'HouseConnect',
    'Renter — looking for a house': 'Mpangaji — anatafuta nyumba',
    'Released by owner': 'Kimeachiliwa na mwenye nyumba',
    'Room number': 'Namba ya chumba',
    'Room type': 'Aina ya chumba',
    'Save': 'Hifadhi',
    'Single room': 'Chumba kimoja',
    'This field is required.': 'Sehemu hii inahitajika.',
    'This phone number is already registered. Please sign in.': 'Namba hii ya simu imesajiliwa tayari. Tafadhali ingia.',
    'Water bill': 'Bili ya maji',
    'e.g. Mikocheni, Arusha, Mwanza': 'mf. Mikocheni, Arusha, Mwanza',
    'month': 'mwezi',
    '/ month': '/ mwezi',
    'rooms': 'vyumba',
    'Room': 'Chumba',
    'until': 'hadi',
    'Registration complete. Welcome to HouseConnect.': 'Usajili umekamilika. Karibu HouseConnect.',
    'Phone number or password is not correct.': 'Namba ya simu au nenosiri si sahihi.',
    'A house owner account is required to manage listings.': 'Unahitaji akaunti ya mwenye nyumba ili kusimamia matangazo.',
    'House owners can only view their own listings.': 'Wenye nyumba wanaweza kuona matangazo yao pekee.',
    'Only renter accounts can request a room.': 'Akaunti za wapangaji pekee zinaweza kuomba chumba.',
    'This room is no longer available.': 'Chumba hiki hakipatikani tena.',
    'Your request was sent to the owner. This room is held for you for 6 hours; only the owner can release it.': 'Ombi lako limetumwa kwa mwenye nyumba. Chumba kimehifadhiwa kwa saa 6; mwenye nyumba pekee anaweza kukiachilia.',
    'House registered. Add exterior photos and rooms next.': 'Nyumba imesajiliwa. Sasa ongeza picha za nje na vyumba.',
    'Room added. You can now add up to 3 room photos.': 'Chumba kimeongezwa. Sasa unaweza kuongeza hadi picha 3 za chumba.',
    'You already have 3 exterior photos.': 'Tayari una picha 3 za nje.',
    'Exterior photo added.': 'Picha ya nje imeongezwa.',
    'You can only manage rooms for your own houses.': 'Unaweza kusimamia vyumba vya nyumba zako pekee.',
    'You can only add photos to your own houses.': 'Unaweza kuongeza picha kwenye nyumba zako pekee.',
    'Only the owner of this house can release this room.': 'Mwenye nyumba hii pekee anaweza kukiachilia chumba hiki.',
    'You already have 3 photos for this room.': 'Tayari una picha 3 za chumba hiki.',
    'The hold has been released and the room is visible again.': 'Chumba kimeachiliwa na kinaonekana tena.',
    'Only a pending room request can be released.': 'Ombi la chumba linalosubiri pekee linaweza kuachiliwa.',
    'You can only accept requests for your own houses.': 'Unaweza kukubali maombi ya nyumba zako pekee.',
    'This room request is no longer waiting for approval.': 'Ombi hili la chumba halisubiri tena idhini.',
    'Request accepted. Issue the contract after you finish negotiating the terms.': 'Ombi limekubaliwa. Toa mkataba baada ya kumaliza kujadiliana masharti.',
    'You can only set contract terms for your own houses.': 'Unaweza kuweka masharti ya mkataba kwa nyumba zako pekee.',
    'Contract terms saved for this house.': 'Masharti ya mkataba wa nyumba hii yamehifadhiwa.',
    'You can only issue contracts for your own houses.': 'Unaweza kutoa mikataba ya nyumba zako pekee.',
    'Accept the room request before issuing a contract.': 'Kubali ombi la chumba kabla ya kutoa mkataba.',
    'A contract has already been issued for this room request.': 'Mkataba wa ombi hili la chumba umetolewa tayari.',
    "Create this house's contract terms before issuing a contract.": 'Unda masharti ya mkataba wa nyumba hii kabla ya kutoa mkataba.',
    'Contract issued. The renter can now download it from their account.': 'Mkataba umetolewa. Mpangaji sasa anaweza kuupakua kwenye akaunti yake.',
    'You do not have permission to download this contract.': 'Huna ruhusa ya kupakua mkataba huu.',
    'Only the renter named in this contract can upload the signed PDF.': 'Mpangaji aliyetajwa kwenye mkataba huu pekee anaweza kupakia PDF iliyosainiwa.',
    'This contract is not waiting for a signed PDF.': 'Mkataba huu hausubiri PDF iliyosainiwa.',
    'Signed contract uploaded. The owner will review it.': 'Mkataba uliosainiwa umepakiwa. Mwenye nyumba ataukagua.',
    'You can only review contracts for your own houses.': 'Unaweza kukagua mikataba ya nyumba zako pekee.',
    'The renter must upload the signed PDF before you can complete this contract.': 'Mpangaji lazima apakie PDF iliyosainiwa kabla hujakamilisha mkataba huu.',
    'Contract marked complete.': 'Mkataba umewekwa kuwa umekamilika.',
    'You do not have permission to download this signed contract.': 'Huna ruhusa ya kupakua mkataba huu uliosainiwa.',
    'Upload a PDF file.': 'Pakia faili la PDF.',
    'The PDF file must be 10 MB or smaller.': 'Faili la PDF lazima liwe MB 10 au chini.',
    'The uploaded file is not a valid PDF.': 'Faili ulilopakia si PDF halali.',
    'New HouseConnect room request': 'Ombi jipya la chumba la HouseConnect',
    'A house can have a maximum of 3 exterior images.': 'Nyumba inaweza kuwa na picha zisizozidi 3 za nje.',
    'A room can have at most 3 images.': 'Chumba kinaweza kuwa na picha zisizozidi 3.',
    'Upload a valid image. The file you uploaded was either not an image or a corrupted image.': 'Pakia picha halali. Faili ulilopakia si picha au limeharibika.',
    'Select a valid choice. That choice is not one of the available choices.': 'Chagua mojawapo ya chaguo zilizopo.',
  };
  const originalText = new WeakMap();
  const originalAttributes = new WeakMap();
  const titleParts = document.title.split(' · ');
  const pageTitle = titleParts[0];
  const titleSuffix = titleParts.length > 1 ? ` · ${titleParts.slice(1).join(' · ')}` : '';
  const language = localStorage.getItem('houseconnect-language');
  let swahili = language === 'sw';
  const theme = localStorage.getItem('houseconnect-theme');
  if (theme === 'dark') body.classList.add('dark');

  document.getElementById('themeToggle')?.addEventListener('click', () => {
    body.classList.toggle('dark');
    localStorage.setItem('houseconnect-theme', body.classList.contains('dark') ? 'dark' : 'light');
  });

  const applyLanguage = () => {
    document.documentElement.lang = swahili ? 'sw' : 'en';
    document.querySelectorAll('[data-en][data-sw]').forEach((element) => {
      element.textContent = swahili ? element.dataset.sw : element.dataset.en;
    });

    const walker = document.createTreeWalker(body, NodeFilter.SHOW_TEXT);
    let node;
    while ((node = walker.nextNode())) {
      if (node.parentElement.closest('[data-en][data-sw], script, style')) continue;
      if (!originalText.has(node)) originalText.set(node, node.nodeValue);
      const english = originalText.get(node);
      const key = english.trim();
      const translated = translations[key];
      if (!translated) {
        node.nodeValue = english;
        continue;
      }
      const start = english.indexOf(key);
      node.nodeValue = `${english.slice(0, start)}${swahili ? translated : key}${english.slice(start + key.length)}`;
    }

    document.querySelectorAll('[placeholder], [aria-label], [title]').forEach((element) => {
      ['placeholder', 'aria-label', 'title'].forEach((attribute) => {
        let originals = originalAttributes.get(element);
        if (!originals) {
          originals = {};
          originalAttributes.set(element, originals);
        }
        if (!(attribute in originals)) {
          originals[attribute] = element.getAttribute(`data-en-${attribute}`) || element.getAttribute(attribute);
        }
        const english = originals[attribute];
        if (!english) return;
        const translated = translations[english];
        if (swahili && translated) element.setAttribute(attribute, translated);
        else element.setAttribute(attribute, english);
      });
    });

    document.title = `${swahili && translations[pageTitle] ? translations[pageTitle] : pageTitle}${titleSuffix}`;
    const toggle = document.getElementById('languageToggle');
    if (toggle) toggle.textContent = swahili ? 'EN' : 'SW';
  };

  applyLanguage();
  document.getElementById('languageToggle')?.addEventListener('click', () => {
    swahili = !swahili;
    localStorage.setItem('houseconnect-language', swahili ? 'sw' : 'en');
    applyLanguage();
  });
})();
