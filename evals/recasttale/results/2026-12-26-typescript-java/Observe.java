import com.eclipsesource.json.*;

public class Observe {
  static class Derived extends JsonObject {
    private static final long serialVersionUID = 1L;
    int calls;
    public JsonObject add(String key, JsonValue value) {
      calls++;
      return super.add(key, value);
    }
  }
  public static void main(String[] args) {
    for (int n : new int[]{0, 1, 2, 260}) {
      for (String key : new String[]{null, "a", "Aa", "BB"}) {
        for (JsonValue value : new JsonValue[]{null, Json.NULL, Json.value(42)}) {
          for (boolean set : new boolean[]{true, false}) {
            Derived obj = new Derived();
            for (int i=0;i<n;i++) obj.add(i%3==2 ? "Aa":"a",i);
            String result;
            try {
              result = String.valueOf(obj == (set ? obj.set(key,value) : obj.add(key,value)));
            } catch (RuntimeException e) {
              result = e.toString();
            }
            System.out.println(result+"|"+obj.calls+"|"+obj+"|"+obj.get("a"));
          }
        }
      }
    }
    for (double v : new double[]{0., -0., 0.1, 1.00000000001, Double.NaN, Double.POSITIVE_INFINITY,Double.NEGATIVE_INFINITY,Double.MAX_VALUE,Double.MIN_VALUE,Float.MIN_VALUE}) {
      for (boolean single : new boolean[]{true,false}) {
        try { System.out.println(single ? Json.value((float)v) : Json.value(v)); }
        catch (RuntimeException e) { System.out.println(e); }
      }
    }
  }
}
