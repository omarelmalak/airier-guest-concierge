# Times Gemini extraction + ImportPayload validation for each mock listing. Writes nothing.
# Run from backend/: doppler run -- bin/rails runner ../docs/benchmarks/airbnb_import.rb
require "benchmark"

Airbnb::ListingFetcher.available_mock_room_ids.each do |room_id|
  listing = Airbnb::ListingFetcher.new.fetch("https://www.airbnb.com/rooms/#{room_id}")
  payload = nil
  seconds = Benchmark.realtime do
    raw = GeminiJsonGenerator.generate(
      system_instruction: Airbnb::ListingImportPrompt.system_instruction,
      user_content: Airbnb::ListingImportPrompt.user_content(listing)
    )
    payload = Airbnb::ImportPayload.normalize(raw, listing: listing)
  end
  fields = payload.property.keys.size
  puts format(
    "room %s: %.1fs  listing_json=%dKB  property_fields=%d  feature_rows=%d  category_rows=%d",
    room_id, seconds, listing.to_json.bytesize / 1024, fields,
    payload.knowledge_category_features.size, payload.property_knowledge_categories.size
  )
end
