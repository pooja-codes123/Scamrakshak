export const MAX_MESSAGE_LENGTH = 5000
export const MIN_MESSAGE_LENGTH = 5

export const ALLOWED_IMAGE_TYPES = ['image/png', 'image/jpeg', 'image/jpg', 'image/webp']
export const MAX_IMAGE_BYTES = 10 * 1024 * 1024 // 10 MB

export const VALIDATION_MESSAGES = {
  en: {
    MSG_EMPTY: 'Please paste or type a message before analyzing.',
    MSG_TOO_SHORT: `Please enter at least ${MIN_MESSAGE_LENGTH} characters so the message can be checked properly.`,
    MSG_TOO_LONG: 'Message is too long ({len} characters). Maximum allowed is {max} characters.',
    IMG_MISSING: 'Please select a screenshot image first.',
    IMG_TYPE: 'Unsupported file type. Please upload a PNG, JPG, or WebP screenshot.',
    IMG_SIZE: 'This image is {size} MB. Please upload a screenshot smaller than 10 MB.',
    URL_EMPTY: 'Please paste a website link to inspect.',
    URL_UNSAFE_SCHEME: 'This link uses an unsafe or unsupported scheme. Only http:// and https:// links can be inspected.',
    URL_INVALID: 'Please enter a valid web address (example: https://example.in/page).',
  },
  hi: {
    MSG_EMPTY: 'जाँचने से पहले कृपया कोई संदेश पेस्ट करें या लिखें।',
    MSG_TOO_SHORT: `सही जाँच के लिए कृपया कम से कम ${MIN_MESSAGE_LENGTH} अक्षर दर्ज करें।`,
    MSG_TOO_LONG: 'संदेश बहुत लंबा है ({len} अक्षर)। अधिकतम सीमा {max} अक्षर है।',
    IMG_MISSING: 'कृपया पहले स्क्रीनशॉट की इमेज चुनें।',
    IMG_TYPE: 'यह फ़ाइल प्रकार समर्थित नहीं है। कृपया PNG, JPG या WebP इमेज अपलोड करें।',
    IMG_SIZE: 'यह इमेज {size} MB की है। कृपया 10 MB से छोटी इमेज अपलोड करें।',
    URL_EMPTY: 'जाँचने के लिए कृपया कोई वेबसाइट लिंक पेस्ट करें।',
    URL_UNSAFE_SCHEME: 'यह लिंक असुरक्षित या असमर्थित स्कीम का उपयोग करता है। केवल http:// और https:// लिंक जाँचे जा सकते हैं।',
    URL_INVALID: 'कृपया मान्य वेब पता दर्ज करें (उदाहरण: https://example.in/page)।',
  },
  gu: {
    MSG_EMPTY: 'તપાસ કરતાં પહેલાં કૃપા કરીને મેસેજ પેસ્ટ કરો અથવા લખો.',
    MSG_TOO_SHORT: `યોગ્ય તપાસ માટે કૃપા કરીને ઓછામાં ઓછા ${MIN_MESSAGE_LENGTH} અક્ષરો દાખલ કરો.`,
    MSG_TOO_LONG: 'મેસેજ ખૂબ લાંબો છે ({len} અક્ષરો). મહત્તમ મર્યાદા {max} અક્ષરો છે.',
    IMG_MISSING: 'કૃપા કરીને પહેલાં સ્ક્રીનશૉટની છબી પસંદ કરો.',
    IMG_TYPE: 'આ ફાઇલ પ્રકાર સમર્થિત નથી. કૃપા કરીને PNG, JPG અથવા WebP છબી અપલોડ કરો.',
    IMG_SIZE: 'આ છબી {size} MB ની છે. કૃપા કરીને 10 MB કરતાં નાની છબી અપલોડ કરો.',
    URL_EMPTY: 'તપાસવા માટે કૃપા કરીને વેબસાઇટ લિંક પેસ્ટ કરો.',
    URL_UNSAFE_SCHEME: 'આ લિંક અસુરક્ષિત અથવા અસમર્થિત સ્કીમ વાપરે છે. માત્ર http:// અને https:// લિંક્સ જ તપાસી શકાય છે.',
    URL_INVALID: 'કૃપા કરીને માન્ય વેબ સરનામું દાખલ કરો (ઉદાહરણ: https://example.in/page).',
  },
}

function getMsg(lang, code, params = {}) {
  const dict = VALIDATION_MESSAGES[lang] || VALIDATION_MESSAGES.en
  let msg = dict[code] || VALIDATION_MESSAGES.en[code] || code
  Object.entries(params).forEach(([k, v]) => {
    msg = msg.replace(`{${k}}`, String(v))
  })
  return msg
}

function isValidHost(hostname) {
  if (!hostname) return false
  if (hostname.includes('.') || hostname === 'localhost') return true
  if (/^\d+$/.test(hostname) && Number(hostname) <= 0xffffffff) return true
  if (/^0x[0-9a-f]+$/i.test(hostname) && Number.parseInt(hostname, 16) <= 0xffffffff) return true
  if (hostname.startsWith('[') && hostname.endsWith(']') && hostname.includes(':')) return true
  return false
}

export function validateMessageInput(text, lang = 'en') {
  const trimmed = (text || '').trim()
  if (!trimmed) {
    return { valid: false, errorCode: 'MSG_EMPTY', error: getMsg(lang, 'MSG_EMPTY') }
  }
  if (trimmed.length < MIN_MESSAGE_LENGTH) {
    return { valid: false, errorCode: 'MSG_TOO_SHORT', error: getMsg(lang, 'MSG_TOO_SHORT') }
  }
  if (trimmed.length > MAX_MESSAGE_LENGTH) {
    return {
      valid: false,
      errorCode: 'MSG_TOO_LONG',
      error: getMsg(lang, 'MSG_TOO_LONG', { len: trimmed.length, max: MAX_MESSAGE_LENGTH }),
    }
  }
  return { valid: true, errorCode: null, error: null }
}

export function validateImageFile(file, lang = 'en') {
  if (!file) {
    return { valid: false, errorCode: 'IMG_MISSING', error: getMsg(lang, 'IMG_MISSING') }
  }
  if (!ALLOWED_IMAGE_TYPES.includes(file.type)) {
    return { valid: false, errorCode: 'IMG_TYPE', error: getMsg(lang, 'IMG_TYPE') }
  }
  if (file.size > MAX_IMAGE_BYTES) {
    const sizeMb = (file.size / (1024 * 1024)).toFixed(1)
    return {
      valid: false,
      errorCode: 'IMG_SIZE',
      error: getMsg(lang, 'IMG_SIZE', { size: sizeMb }),
    }
  }
  return { valid: true, errorCode: null, error: null }
}

export function validateUrlInput(rawUrl, lang = 'en') {
  const trimmed = (rawUrl || '').trim()
  if (!trimmed) {
    return { valid: false, errorCode: 'URL_EMPTY', error: getMsg(lang, 'URL_EMPTY') }
  }

  if (/\s/.test(trimmed)) {
    return { valid: false, errorCode: 'URL_INVALID', error: getMsg(lang, 'URL_INVALID') }
  }

  if (/^(javascript|data|vbscript|file|blob|about|mailto|tel|sms):/i.test(trimmed)) {
    return {
      valid: false,
      errorCode: 'URL_UNSAFE_SCHEME',
      error: getMsg(lang, 'URL_UNSAFE_SCHEME'),
    }
  }

  let candidate
  if (/^[a-z][a-z0-9+.-]*:\/\//i.test(trimmed)) {
    if (!/^https?:\/\//i.test(trimmed)) {
      return {
        valid: false,
        errorCode: 'URL_UNSAFE_SCHEME',
        error: getMsg(lang, 'URL_UNSAFE_SCHEME'),
      }
    }
    candidate = trimmed
  } else if (/^(?:\[[^\]]+\]|[a-z0-9.-]+):\d{1,5}(?:[/?#]|$)/i.test(trimmed)) {
    candidate = `http://${trimmed}`
  } else if (/^[a-z][a-z0-9+.-]*:/i.test(trimmed)) {
    return {
      valid: false,
      errorCode: 'URL_UNSAFE_SCHEME',
      error: getMsg(lang, 'URL_UNSAFE_SCHEME'),
    }
  } else {
    candidate = `http://${trimmed}`
  }

  try {
    const parsed = new URL(candidate)
    if (!isValidHost(parsed.hostname)) {
      return { valid: false, errorCode: 'URL_INVALID', error: getMsg(lang, 'URL_INVALID') }
    }
    return { valid: true, normalized: parsed.href, errorCode: null, error: null }
  } catch {
    return { valid: false, errorCode: 'URL_INVALID', error: getMsg(lang, 'URL_INVALID') }
  }
}