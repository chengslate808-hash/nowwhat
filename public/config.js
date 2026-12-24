// Site settings. Leave a value empty and that feature stays off (no blank ad boxes).
window.NW = {
  // From AdSense once your site is approved, e.g. "ca-pub-1234567890123456"
  adsenseClient: "",
  // Ad unit IDs from AdSense > Ads > By ad unit (display ads). top = under the ticker, mid = between the two rows.
  adSlots: { top: "", mid: "" },
  // Email capture after a visitor's first pick ("results at 7am"). Off until set. Use a newsletter tool that does
  // double opt-in itself (e.g. Buttondown: action "https://buttondown.com/api/emails/embed-subscribe/YOUR_NAME", field "email").
  emailForm: { action: "", field: "email" },
};
