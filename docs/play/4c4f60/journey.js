//region block: polyfills
if (typeof ArrayBuffer.isView === 'undefined') {
  ArrayBuffer.isView = function (a) {
    return a != null && a.__proto__ != null && a.__proto__.__proto__ === Int8Array.prototype.__proto__;
  };
}
if (typeof Array.prototype.fill === 'undefined') {
  // Polyfill from https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Global_Objects/Array/fill#Polyfill
  Object.defineProperty(Array.prototype, 'fill', {value: function (value) {
    // Steps 1-2.
    if (this == null) {
      throw new TypeError('this is null or not defined');
    }
    var O = Object(this); // Steps 3-5.
    var len = O.length >>> 0; // Steps 6-7.
    var start = arguments[1];
    var relativeStart = start >> 0; // Step 8.
    var k = relativeStart < 0 ? Math.max(len + relativeStart, 0) : Math.min(relativeStart, len); // Steps 9-10.
    var end = arguments[2];
    var relativeEnd = end === undefined ? len : end >> 0; // Step 11.
    var finalValue = relativeEnd < 0 ? Math.max(len + relativeEnd, 0) : Math.min(relativeEnd, len); // Step 12.
    while (k < finalValue) {
      O[k] = value;
      k++;
    }
    ; // Step 13.
    return O;
  }});
}
[Int8Array, Int16Array, Uint16Array, Int32Array, Float32Array, Float64Array].forEach(function (TypedArray) {
  if (typeof TypedArray.prototype.fill === 'undefined') {
    Object.defineProperty(TypedArray.prototype, 'fill', {value: Array.prototype.fill});
  }
});
if (typeof Math.hypot === 'undefined') {
  Math.hypot = function () {
    var y = 0;
    var length = arguments.length;
    for (var i = 0; i < length; i++) {
      if (arguments[i] === Infinity || arguments[i] === -Infinity) {
        return Infinity;
      }
      y += arguments[i] * arguments[i];
    }
    return Math.sqrt(y);
  };
}
if (typeof Math.clz32 === 'undefined') {
  Math.clz32 = function (log, LN2) {
    return function (x) {
      var asUint = x >>> 0;
      if (asUint === 0) {
        return 32;
      }
      return 31 - (log(asUint) / LN2 | 0) | 0; // the "| 0" acts like math.floor
    };
  }(Math.log, Math.LN2);
}
if (typeof String.prototype.startsWith === 'undefined') {
  Object.defineProperty(String.prototype, 'startsWith', {value: function (searchString, position) {
    position = position || 0;
    return this.lastIndexOf(searchString, position) === position;
  }});
}
if (typeof Math.imul === 'undefined') {
  Math.imul = function imul(a, b) {
    return (a & 4.29490176E9) * (b & 65535) + (a & 65535) * (b | 0) | 0;
  };
}
//endregion
(function (root, factory) {
  if (typeof define === 'function' && define.amd)
    define(['exports'], factory);
  else if (typeof exports === 'object')
    factory(module.exports);
  else
    root.journey = factory(typeof journey === 'undefined' ? {} : journey);
}(this, function (_) {
  'use strict';
  //region block: imports
  var clz32 = Math.clz32;
  var isView = ArrayBuffer.isView;
  var imul = Math.imul;
  var hypot = Math.hypot;
  //endregion
  //region block: pre-declaration
  setMetadataFor(CharSequence, 'CharSequence', interfaceMeta);
  setMetadataFor(Comparable, 'Comparable', interfaceMeta);
  setMetadataFor(Number_0, 'Number', classMeta);
  setMetadataFor(Unit, 'Unit', objectMeta);
  setMetadataFor(IntCompanionObject, 'IntCompanionObject', objectMeta);
  setMetadataFor(DoubleCompanionObject, 'DoubleCompanionObject', objectMeta);
  setMetadataFor(Comparator, 'Comparator', interfaceMeta);
  setMetadataFor(Collection, 'Collection', interfaceMeta);
  setMetadataFor(AbstractCollection, 'AbstractCollection', classMeta, VOID, [Collection]);
  setMetadataFor(MutableIterable, 'MutableIterable', interfaceMeta);
  setMetadataFor(AbstractMutableCollection, 'AbstractMutableCollection', classMeta, AbstractCollection, [AbstractCollection, Collection, MutableIterable]);
  setMetadataFor(IteratorImpl, 'IteratorImpl', classMeta);
  setMetadataFor(ListIteratorImpl, 'ListIteratorImpl', classMeta, IteratorImpl);
  setMetadataFor(List, 'List', interfaceMeta, VOID, [Collection]);
  setMetadataFor(AbstractMutableList, 'AbstractMutableList', classMeta, AbstractMutableCollection, [AbstractMutableCollection, Collection, List, MutableIterable]);
  setMetadataFor(RandomAccess, 'RandomAccess', interfaceMeta);
  setMetadataFor(SubList, 'SubList', classMeta, AbstractMutableList, [AbstractMutableList, RandomAccess]);
  setMetadataFor(Map_0, 'Map', interfaceMeta);
  setMetadataFor(AbstractMap, 'AbstractMap', classMeta, VOID, [Map_0]);
  setMetadataFor(AbstractMutableMap, 'AbstractMutableMap', classMeta, AbstractMap, [AbstractMap, Map_0]);
  setMetadataFor(Set, 'Set', interfaceMeta, VOID, [Collection]);
  setMetadataFor(AbstractMutableSet, 'AbstractMutableSet', classMeta, AbstractMutableCollection, [AbstractMutableCollection, Set, Collection, MutableIterable]);
  setMetadataFor(Companion, 'Companion', objectMeta);
  setMetadataFor(ArrayList, 'ArrayList', classMeta, AbstractMutableList, [AbstractMutableList, Collection, List, MutableIterable, RandomAccess], ArrayList_init_$Create$);
  setMetadataFor(HashMap, 'HashMap', classMeta, AbstractMutableMap, [AbstractMutableMap, Map_0], HashMap_init_$Create$);
  setMetadataFor(HashMapKeys, 'HashMapKeys', classMeta, AbstractMutableSet, [Set, Collection, MutableIterable, AbstractMutableSet]);
  setMetadataFor(HashMapValues, 'HashMapValues', classMeta, AbstractMutableCollection, [Collection, MutableIterable, AbstractMutableCollection]);
  setMetadataFor(HashMapEntrySetBase, 'HashMapEntrySetBase', classMeta, AbstractMutableSet, [Set, Collection, MutableIterable, AbstractMutableSet]);
  setMetadataFor(HashMapEntrySet, 'HashMapEntrySet', classMeta, HashMapEntrySetBase);
  setMetadataFor(HashMapKeysDefault$iterator$1, VOID, classMeta);
  setMetadataFor(HashMapKeysDefault, 'HashMapKeysDefault', classMeta, AbstractMutableSet);
  setMetadataFor(HashMapValuesDefault$iterator$1, VOID, classMeta);
  setMetadataFor(HashMapValuesDefault, 'HashMapValuesDefault', classMeta, AbstractMutableCollection);
  setMetadataFor(HashSet, 'HashSet', classMeta, AbstractMutableSet, [AbstractMutableSet, Set, Collection, MutableIterable], HashSet_init_$Create$);
  setMetadataFor(Companion_0, 'Companion', objectMeta);
  setMetadataFor(Itr, 'Itr', classMeta);
  setMetadataFor(KeysItr, 'KeysItr', classMeta, Itr);
  setMetadataFor(ValuesItr, 'ValuesItr', classMeta, Itr);
  setMetadataFor(EntriesItr, 'EntriesItr', classMeta, Itr);
  setMetadataFor(Entry, 'Entry', interfaceMeta);
  setMetadataFor(EntryRef, 'EntryRef', classMeta, VOID, [Entry]);
  function containsAllEntries(m) {
    var tmp$ret$0;
    $l$block_0: {
      // Inline function 'kotlin.collections.all' call
      var tmp;
      if (isInterface(m, Collection)) {
        tmp = m.isEmpty_y1axqb_k$();
      } else {
        tmp = false;
      }
      if (tmp) {
        tmp$ret$0 = true;
        break $l$block_0;
      }
      var tmp0_iterator = m.iterator_jk1svi_k$();
      while (tmp0_iterator.hasNext_bitz1p_k$()) {
        var element = tmp0_iterator.next_20eer_k$();
        // Inline function 'kotlin.collections.InternalMap.containsAllEntries.<anonymous>' call
        // Inline function 'kotlin.js.unsafeCast' call
        // Inline function 'kotlin.js.asDynamic' call
        var entry = element;
        var tmp_0;
        if (!(entry == null) ? isInterface(entry, Entry) : false) {
          tmp_0 = this.containsOtherEntry_yvdc55_k$(entry);
        } else {
          tmp_0 = false;
        }
        if (!tmp_0) {
          tmp$ret$0 = false;
          break $l$block_0;
        }
      }
      tmp$ret$0 = true;
    }
    return tmp$ret$0;
  }
  setMetadataFor(InternalMap, 'InternalMap', interfaceMeta);
  setMetadataFor(InternalHashMap, 'InternalHashMap', classMeta, VOID, [InternalMap], InternalHashMap_init_$Create$);
  setMetadataFor(LinkedHashMap, 'LinkedHashMap', classMeta, HashMap, [HashMap, Map_0], LinkedHashMap_init_$Create$);
  setMetadataFor(LinkedHashSet, 'LinkedHashSet', classMeta, HashSet, [HashSet, Set, Collection, MutableIterable], LinkedHashSet_init_$Create$);
  setMetadataFor(KProperty1, 'KProperty1', interfaceMeta);
  setMetadataFor(StringBuilder, 'StringBuilder', classMeta, VOID, [CharSequence], StringBuilder_init_$Create$_0);
  setMetadataFor(Companion_1, 'Companion', objectMeta);
  setMetadataFor(Regex, 'Regex', classMeta);
  setMetadataFor(MatchGroup, 'MatchGroup', classMeta);
  setMetadataFor(findNext$1$groups$1, VOID, classMeta, AbstractCollection, [Collection, AbstractCollection]);
  setMetadataFor(AbstractList, 'AbstractList', classMeta, AbstractCollection, [AbstractCollection, List]);
  setMetadataFor(findNext$1$groupValues$1, VOID, classMeta, AbstractList);
  setMetadataFor(findNext$1, VOID, classMeta);
  setMetadataFor(_no_name_provided__qut3iv, VOID, classMeta);
  setMetadataFor(_no_name_provided__qut3iv_0, VOID, classMeta);
  setMetadataFor(Companion_2, 'Companion', objectMeta);
  setMetadataFor(Char, 'Char', classMeta, VOID, [Comparable]);
  setMetadataFor(Companion_3, 'Companion', objectMeta);
  setMetadataFor(Enum, 'Enum', classMeta, VOID, [Comparable]);
  setMetadataFor(arrayIterator$1, VOID, classMeta);
  setMetadataFor(Companion_4, 'Companion', objectMeta);
  setMetadataFor(Long, 'Long', classMeta, Number_0, [Number_0, Comparable]);
  setMetadataFor(Digit, 'Digit', objectMeta);
  setMetadataFor(Exception, 'Exception', classMeta, Error, VOID, Exception_init_$Create$);
  setMetadataFor(RuntimeException, 'RuntimeException', classMeta, Exception, VOID, RuntimeException_init_$Create$);
  setMetadataFor(IllegalArgumentException, 'IllegalArgumentException', classMeta, RuntimeException, VOID, IllegalArgumentException_init_$Create$);
  setMetadataFor(IndexOutOfBoundsException, 'IndexOutOfBoundsException', classMeta, RuntimeException, VOID, IndexOutOfBoundsException_init_$Create$);
  setMetadataFor(IllegalStateException, 'IllegalStateException', classMeta, RuntimeException, VOID, IllegalStateException_init_$Create$);
  setMetadataFor(UnsupportedOperationException, 'UnsupportedOperationException', classMeta, RuntimeException, VOID, UnsupportedOperationException_init_$Create$);
  setMetadataFor(NoSuchElementException, 'NoSuchElementException', classMeta, RuntimeException, VOID, NoSuchElementException_init_$Create$);
  setMetadataFor(NumberFormatException, 'NumberFormatException', classMeta, IllegalArgumentException, VOID, NumberFormatException_init_$Create$);
  setMetadataFor(ConcurrentModificationException, 'ConcurrentModificationException', classMeta, RuntimeException, VOID, ConcurrentModificationException_init_$Create$);
  setMetadataFor(ArithmeticException, 'ArithmeticException', classMeta, RuntimeException, VOID, ArithmeticException_init_$Create$);
  setMetadataFor(NullPointerException, 'NullPointerException', classMeta, RuntimeException, VOID, NullPointerException_init_$Create$);
  setMetadataFor(ClassCastException, 'ClassCastException', classMeta, RuntimeException, VOID, ClassCastException_init_$Create$);
  setMetadataFor(UninitializedPropertyAccessException, 'UninitializedPropertyAccessException', classMeta, RuntimeException, VOID, UninitializedPropertyAccessException_init_$Create$);
  setMetadataFor(SubList_0, 'SubList', classMeta, AbstractList, [AbstractList, RandomAccess]);
  setMetadataFor(IteratorImpl_0, 'IteratorImpl', classMeta);
  setMetadataFor(ListIteratorImpl_0, 'ListIteratorImpl', classMeta, IteratorImpl_0);
  setMetadataFor(Companion_5, 'Companion', objectMeta);
  setMetadataFor(AbstractMap$values$1$iterator$1, VOID, classMeta);
  setMetadataFor(Companion_6, 'Companion', objectMeta);
  setMetadataFor(AbstractMap$values$1, VOID, classMeta, AbstractCollection);
  setMetadataFor(Companion_7, 'Companion', objectMeta);
  setMetadataFor(Companion_8, 'Companion', objectMeta);
  setMetadataFor(ArrayDeque, 'ArrayDeque', classMeta, AbstractMutableList, VOID, ArrayDeque_init_$Create$);
  setMetadataFor(EmptyList, 'EmptyList', objectMeta, VOID, [List, RandomAccess]);
  setMetadataFor(ArrayAsCollection, 'ArrayAsCollection', classMeta, VOID, [Collection]);
  setMetadataFor(EmptyIterator, 'EmptyIterator', objectMeta);
  setMetadataFor(MapWithDefault, 'MapWithDefault', interfaceMeta, VOID, [Map_0]);
  setMetadataFor(EmptyMap, 'EmptyMap', objectMeta, VOID, [Map_0]);
  setMetadataFor(IntIterator, 'IntIterator', classMeta);
  setMetadataFor(TransformingSequence$iterator$1, VOID, classMeta);
  setMetadataFor(TransformingSequence, 'TransformingSequence', classMeta);
  setMetadataFor(TakeWhileSequence$iterator$1, VOID, classMeta);
  setMetadataFor(TakeWhileSequence, 'TakeWhileSequence', classMeta);
  setMetadataFor(EmptySequence, 'EmptySequence', objectMeta);
  setMetadataFor(GeneratorSequence$iterator$1, VOID, classMeta);
  setMetadataFor(GeneratorSequence, 'GeneratorSequence', classMeta);
  setMetadataFor(EmptySet, 'EmptySet', objectMeta, VOID, [Set]);
  setMetadataFor(NaturalOrderComparator, 'NaturalOrderComparator', objectMeta, VOID, [Comparator]);
  setMetadataFor(Random, 'Random', classMeta);
  setMetadataFor(Default, 'Default', objectMeta, Random);
  setMetadataFor(Companion_9, 'Companion', objectMeta);
  setMetadataFor(XorWowRandom, 'XorWowRandom', classMeta, Random);
  setMetadataFor(Companion_10, 'Companion', objectMeta);
  setMetadataFor(IntProgression, 'IntProgression', classMeta);
  setMetadataFor(IntRange, 'IntRange', classMeta, IntProgression);
  setMetadataFor(IntProgressionIterator, 'IntProgressionIterator', classMeta, IntIterator);
  setMetadataFor(Companion_11, 'Companion', objectMeta);
  setMetadataFor(DelimitedRangesSequence$iterator$1, VOID, classMeta);
  setMetadataFor(DelimitedRangesSequence, 'DelimitedRangesSequence', classMeta);
  setMetadataFor(UnsafeLazyImpl, 'UnsafeLazyImpl', classMeta);
  setMetadataFor(UNINITIALIZED_VALUE, 'UNINITIALIZED_VALUE', objectMeta);
  setMetadataFor(Pair, 'Pair', classMeta);
  setMetadataFor(Triple, 'Triple', classMeta);
  setMetadataFor(Companion_12, 'Companion', objectMeta);
  setMetadataFor(Sample, 'Sample', classMeta);
  setMetadataFor(Fingers, 'Fingers', classMeta);
  setMetadataFor(Companion_13, 'Companion', objectMeta);
  setMetadataFor(MlModel, 'MlModel', objectMeta);
  function get_keepsTurns() {
    return false;
  }
  setMetadataFor(GameInfo, 'GameInfo', interfaceMeta);
  setMetadataFor(Cmd, 'Cmd', classMeta);
  function tick(g) {
    return get_NONE();
  }
  function ticked(g) {
  }
  setMetadataFor(Recognizer, 'Recognizer', interfaceMeta);
  function best$default(f, margin, $super) {
    margin = margin === VOID ? 0.0 : margin;
    return $super === VOID ? this.best_k99raf_k$(f, margin) : $super.best_k99raf_k$.call(this, f, margin);
  }
  setMetadataFor(TurnModel, 'TurnModel', interfaceMeta);
  setMetadataFor(MlpTurnModel, 'MlpTurnModel', classMeta, VOID, [TurnModel]);
  setMetadataFor(Companion_14, 'Companion', objectMeta);
  setMetadataFor(Reading, 'Reading', classMeta, VOID, VOID, Reading);
  setMetadataFor(Stroke, 'Stroke', classMeta, VOID, VOID, Stroke);
  setMetadataFor(Companion_15, 'Companion', objectMeta);
  setMetadataFor(LearnedRecognizer, 'LearnedRecognizer', classMeta, VOID, [Recognizer], LearnedRecognizer);
  setMetadataFor(Companion_16, 'Companion', objectMeta);
  setMetadataFor(Camera, 'Camera', classMeta);
  function night$default(x, y, r, strength, at, $super) {
    at = at === VOID ? null : at;
    var tmp;
    if ($super === VOID) {
      this.night_6dhu15_k$(x, y, r, strength, at);
      tmp = Unit_instance;
    } else {
      tmp = $super.night_6dhu15_k$.call(this, x, y, r, strength, at);
    }
    return tmp;
  }
  setMetadataFor(Gfx, 'Gfx', interfaceMeta);
  setMetadataFor(Companion_17, 'Companion', objectMeta);
  setMetadataFor(State, 'State', classMeta, Enum);
  setMetadataFor(Shore, 'Shore', classMeta);
  setMetadataFor(Source, 'Source', interfaceMeta);
  setMetadataFor(JourneyGame$crowned$1$1, VOID, classMeta, VOID, [Source]);
  setMetadataFor(JourneyGame$sunny$1$1, VOID, classMeta, VOID, [Source]);
  setMetadataFor(JourneyGame, 'JourneyGame', classMeta);
  setMetadataFor(Spec, 'Spec', classMeta);
  setMetadataFor(Zone, 'Zone', classMeta);
  setMetadataFor(JourneyMap$Companion$load$Raw, 'Raw', classMeta);
  setMetadataFor(Companion_18, 'Companion', objectMeta);
  setMetadataFor(JourneyMap, 'JourneyMap', classMeta);
  setMetadataFor(Companion_19, 'Companion', objectMeta);
  setMetadataFor(Start, 'Start', classMeta, VOID, VOID, Start);
  setMetadataFor(Companion_20, 'Companion', objectMeta);
  setMetadataFor(sam$kotlin_Comparator$0, 'sam$kotlin_Comparator$0', classMeta, VOID, [Comparator]);
  setMetadataFor(JourneySession$info$1, VOID, classMeta, VOID, [GameInfo]);
  setMetadataFor(JourneySession, 'JourneySession', classMeta);
  setMetadataFor(Input, 'Input', classMeta);
  setMetadataFor(Replay, 'Replay', classMeta);
  setMetadataFor(Earlier, 'Earlier', classMeta, VOID, VOID, Earlier);
  setMetadataFor(Companion_21, 'Companion', objectMeta);
  setMetadataFor(Bit, 'Bit', classMeta);
  setMetadataFor(Wave, 'Wave', classMeta);
  setMetadataFor(Flight, 'Flight', classMeta);
  setMetadataFor(Wire, 'Wire', classMeta);
  setMetadataFor(Decor, 'Decor', classMeta);
  setMetadataFor(Shade, 'Shade', classMeta);
  setMetadataFor(Caption, 'Caption', classMeta);
  setMetadataFor(Area, 'Area', classMeta);
  setMetadataFor(Scene, 'Scene', classMeta);
  setMetadataFor(Knob, 'Knob', classMeta);
  setMetadataFor(Companion_22, 'Companion', objectMeta);
  setMetadataFor(Settings, 'Settings', classMeta);
  setMetadataFor(Play, 'Play', classMeta);
  setMetadataFor(Sounds, 'Sounds', objectMeta);
  setMetadataFor(Event, 'Event', classMeta);
  setMetadataFor(Channel, 'Channel', classMeta);
  setMetadataFor(Gem, 'Gem', classMeta);
  function has(cx, cy) {
    var tmp;
    var containsLower = this.get_x_1mhr67_k$();
    if (cx <= this.get_x1_kntnlq_k$() ? containsLower <= cx : false) {
      var containsLower_0 = this.get_y_1mhr68_k$();
      tmp = cy <= this.get_y1_kntnkv_k$() ? containsLower_0 <= cy : false;
    } else {
      tmp = false;
    }
    return tmp;
  }
  function get_midX() {
    return (this.get_x_1mhr67_k$() + this.get_x1_kntnlq_k$() | 0) / 2.0;
  }
  function get_midY() {
    return (this.get_y_1mhr68_k$() + this.get_y1_kntnkv_k$() | 0) / 2.0;
  }
  setMetadataFor(Placed, 'Placed', interfaceMeta);
  function get_runs() {
    return (this.get_on_kntnrs_k$() ? this.get_hold_wonf2g_k$() > 0 : false) ? !this.get_done_wokv63_k$() : false;
  }
  setMetadataFor(Timed, 'Timed', interfaceMeta, VOID, [Source, Placed]);
  setMetadataFor(Button, 'Button', classMeta, VOID, [Timed]);
  setMetadataFor(Plate, 'Plate', classMeta, VOID, [Source, Placed]);
  setMetadataFor(Target, 'Target', classMeta, VOID, [Timed]);
  setMetadataFor(Star, 'Star', classMeta, VOID, [Source]);
  setMetadataFor(Gate, 'Gate', classMeta);
  setMetadataFor(Bridge, 'Bridge', classMeta);
  setMetadataFor(Companion_23, 'Companion', objectMeta);
  setMetadataFor(Sheep, 'Sheep', classMeta);
  setMetadataFor(Harp, 'Harp', classMeta);
  setMetadataFor(HarpRoom, 'HarpRoom', classMeta);
  setMetadataFor(Lamp, 'Lamp', classMeta);
  setMetadataFor(Room, 'Room', classMeta);
  setMetadataFor(View, 'View', classMeta);
  setMetadataFor(Sling, 'Sling', classMeta);
  setMetadataFor(Stone, 'Stone', classMeta);
  setMetadataFor(Twin, 'Twin', classMeta);
  setMetadataFor(Sun, 'Sun', classMeta, VOID, [Placed]);
  setMetadataFor(Laps, 'Laps', classMeta, VOID, [Source]);
  setMetadataFor(Portal, 'Portal', classMeta);
  setMetadataFor(SeaPath, 'SeaPath', classMeta);
  setMetadataFor(Lane, 'Lane', classMeta);
  setMetadataFor(Saul, 'Saul', classMeta);
  setMetadataFor(Spear, 'Spear', classMeta);
  setMetadataFor(StuckSpear, 'StuckSpear', classMeta);
  setMetadataFor(Companion_24, 'Companion', objectMeta);
  setMetadataFor(Tower, 'Tower', classMeta, VOID, [Source]);
  setMetadataFor(Attack, 'Attack', classMeta);
  setMetadataFor(Region, 'Region', classMeta);
  setMetadataFor(Show, 'Show', classMeta);
  setMetadataFor(Run, 'Run', classMeta);
  setMetadataFor(Place, 'Place', classMeta);
  setMetadataFor(CanvasGfx, 'CanvasGfx', classMeta, VOID, [Gfx]);
  setMetadataFor(Math_0, 'Math', objectMeta);
  //endregion
  function CharSequence() {
  }
  function Comparable() {
  }
  function Number_0() {
  }
  function Unit() {
  }
  protoOf(Unit).toString = function () {
    return 'kotlin.Unit';
  };
  var Unit_instance;
  function Unit_getInstance() {
    return Unit_instance;
  }
  function IntCompanionObject() {
    this.MIN_VALUE = -2147483648;
    this.MAX_VALUE = 2147483647;
    this.SIZE_BYTES = 4;
    this.SIZE_BITS = 32;
  }
  protoOf(IntCompanionObject).get_MIN_VALUE_7nmmor_k$ = function () {
    return this.MIN_VALUE;
  };
  protoOf(IntCompanionObject).get_MAX_VALUE_54a9lf_k$ = function () {
    return this.MAX_VALUE;
  };
  protoOf(IntCompanionObject).get_SIZE_BYTES_qphg4q_k$ = function () {
    return this.SIZE_BYTES;
  };
  protoOf(IntCompanionObject).get_SIZE_BITS_7qhjj9_k$ = function () {
    return this.SIZE_BITS;
  };
  var IntCompanionObject_instance;
  function IntCompanionObject_getInstance() {
    return IntCompanionObject_instance;
  }
  function DoubleCompanionObject() {
    this.MIN_VALUE = 4.9E-324;
    this.MAX_VALUE = 1.7976931348623157E308;
    this.POSITIVE_INFINITY = Infinity;
    this.NEGATIVE_INFINITY = -Infinity;
    this.NaN = NaN;
    this.SIZE_BYTES = 8;
    this.SIZE_BITS = 64;
  }
  protoOf(DoubleCompanionObject).get_MIN_VALUE_7nmmor_k$ = function () {
    return this.MIN_VALUE;
  };
  protoOf(DoubleCompanionObject).get_MAX_VALUE_54a9lf_k$ = function () {
    return this.MAX_VALUE;
  };
  protoOf(DoubleCompanionObject).get_POSITIVE_INFINITY_yq30fv_k$ = function () {
    return this.POSITIVE_INFINITY;
  };
  protoOf(DoubleCompanionObject).get_NEGATIVE_INFINITY_e9bp9z_k$ = function () {
    return this.NEGATIVE_INFINITY;
  };
  protoOf(DoubleCompanionObject).get_NaN_18jnv2_k$ = function () {
    return this.NaN;
  };
  protoOf(DoubleCompanionObject).get_SIZE_BYTES_qphg4q_k$ = function () {
    return this.SIZE_BYTES;
  };
  protoOf(DoubleCompanionObject).get_SIZE_BITS_7qhjj9_k$ = function () {
    return this.SIZE_BITS;
  };
  var DoubleCompanionObject_instance;
  function DoubleCompanionObject_getInstance() {
    return DoubleCompanionObject_instance;
  }
  function Comparator() {
  }
  function isNaN_0(_this__u8e3s4) {
    return !(_this__u8e3s4 === _this__u8e3s4);
  }
  function takeHighestOneBit(_this__u8e3s4) {
    var tmp;
    if (_this__u8e3s4 === 0) {
      tmp = 0;
    } else {
      var tmp_0 = 32 - 1 | 0;
      // Inline function 'kotlin.countLeadingZeroBits' call
      tmp = 1 << (tmp_0 - clz32(_this__u8e3s4) | 0);
    }
    return tmp;
  }
  function collectionToArray(collection) {
    return collectionToArrayCommonImpl(collection);
  }
  function terminateCollectionToArray(collectionSize, array) {
    return array;
  }
  function arrayOfNulls(reference, size) {
    // Inline function 'kotlin.js.unsafeCast' call
    // Inline function 'kotlin.arrayOfNulls' call
    // Inline function 'kotlin.js.asDynamic' call
    return fillArrayVal(Array(size), null);
  }
  function listOf(element) {
    return arrayListOf([element]);
  }
  function mapCapacity(expectedSize) {
    return expectedSize;
  }
  function mapOf(pair) {
    return hashMapOf([pair]);
  }
  function checkCountOverflow(count) {
    if (count < 0) {
      throwCountOverflow();
    }
    return count;
  }
  function setOf(element) {
    return hashSetOf([element]);
  }
  function sort(_this__u8e3s4) {
    collectionsSort(_this__u8e3s4, naturalOrder());
  }
  function checkIndexOverflow(index) {
    if (index < 0) {
      throwIndexOverflow();
    }
    return index;
  }
  function sortWith(_this__u8e3s4, comparator) {
    collectionsSort(_this__u8e3s4, comparator);
  }
  function arrayCopy(source, destination, destinationOffset, startIndex, endIndex) {
    Companion_instance_5.checkRangeIndexes_a38xj7_k$(startIndex, endIndex, source.length);
    var rangeSize = endIndex - startIndex | 0;
    Companion_instance_5.checkRangeIndexes_a38xj7_k$(destinationOffset, destinationOffset + rangeSize | 0, destination.length);
    if (isView(destination) ? isView(source) : false) {
      // Inline function 'kotlin.js.asDynamic' call
      var subrange = source.subarray(startIndex, endIndex);
      // Inline function 'kotlin.js.asDynamic' call
      destination.set(subrange, destinationOffset);
    } else {
      if (!(source === destination) ? true : destinationOffset <= startIndex) {
        var inductionVariable = 0;
        if (inductionVariable < rangeSize)
          do {
            var index = inductionVariable;
            inductionVariable = inductionVariable + 1 | 0;
            destination[destinationOffset + index | 0] = source[startIndex + index | 0];
          }
           while (inductionVariable < rangeSize);
      } else {
        var inductionVariable_0 = rangeSize - 1 | 0;
        if (0 <= inductionVariable_0)
          do {
            var index_0 = inductionVariable_0;
            inductionVariable_0 = inductionVariable_0 + -1 | 0;
            destination[destinationOffset + index_0 | 0] = source[startIndex + index_0 | 0];
          }
           while (0 <= inductionVariable_0);
      }
    }
  }
  function copyToArray(collection) {
    var tmp;
    // Inline function 'kotlin.js.asDynamic' call
    if (collection.toArray !== undefined) {
      // Inline function 'kotlin.js.unsafeCast' call
      // Inline function 'kotlin.js.asDynamic' call
      tmp = collection.toArray();
    } else {
      // Inline function 'kotlin.js.unsafeCast' call
      // Inline function 'kotlin.js.asDynamic' call
      tmp = collectionToArray(collection);
    }
    return tmp;
  }
  function collectionsSort(list, comparator) {
    if (list.get_size_woubt6_k$() <= 1)
      return Unit_instance;
    var array = copyToArray(list);
    sortArrayWith(array, comparator);
    var inductionVariable = 0;
    var last = array.length;
    if (inductionVariable < last)
      do {
        var i = inductionVariable;
        inductionVariable = inductionVariable + 1 | 0;
        list.set_82063s_k$(i, array[i]);
      }
       while (inductionVariable < last);
  }
  function AbstractMutableCollection() {
    AbstractCollection.call(this);
  }
  protoOf(AbstractMutableCollection).addAll_h3ej1q_k$ = function (elements) {
    this.checkIsMutable_h5js84_k$();
    var modified = false;
    var tmp0_iterator = elements.iterator_jk1svi_k$();
    while (tmp0_iterator.hasNext_bitz1p_k$()) {
      var element = tmp0_iterator.next_20eer_k$();
      if (this.add_utx5q5_k$(element))
        modified = true;
    }
    return modified;
  };
  protoOf(AbstractMutableCollection).toJSON = function () {
    return this.toArray();
  };
  protoOf(AbstractMutableCollection).checkIsMutable_h5js84_k$ = function () {
  };
  function IteratorImpl($outer) {
    this.$this_1 = $outer;
    this.index_1 = 0;
    this.last_1 = -1;
  }
  protoOf(IteratorImpl).hasNext_bitz1p_k$ = function () {
    return this.index_1 < this.$this_1.get_size_woubt6_k$();
  };
  protoOf(IteratorImpl).next_20eer_k$ = function () {
    if (!this.hasNext_bitz1p_k$())
      throw NoSuchElementException_init_$Create$();
    var tmp = this;
    var tmp1 = this.index_1;
    this.index_1 = tmp1 + 1 | 0;
    tmp.last_1 = tmp1;
    return this.$this_1.get_c1px32_k$(this.last_1);
  };
  protoOf(IteratorImpl).remove_ldkf9o_k$ = function () {
    // Inline function 'kotlin.check' call
    // Inline function 'kotlin.contracts.contract' call
    if (!!(this.last_1 === -1)) {
      // Inline function 'kotlin.collections.IteratorImpl.remove.<anonymous>' call
      var message = 'Call next() or previous() before removing element from the iterator.';
      throw IllegalStateException_init_$Create$_0(toString_1(message));
    }
    this.$this_1.removeAt_6niowx_k$(this.last_1);
    this.index_1 = this.last_1;
    this.last_1 = -1;
  };
  function ListIteratorImpl($outer, index) {
    this.$this_2 = $outer;
    IteratorImpl.call(this, $outer);
    Companion_instance_5.checkPositionIndex_xiph8v_k$(index, this.$this_2.get_size_woubt6_k$());
    this.index_1 = index;
  }
  protoOf(ListIteratorImpl).hasPrevious_qh0629_k$ = function () {
    return this.index_1 > 0;
  };
  protoOf(ListIteratorImpl).nextIndex_jshxun_k$ = function () {
    return this.index_1;
  };
  protoOf(ListIteratorImpl).previous_l2dfd5_k$ = function () {
    if (!this.hasPrevious_qh0629_k$())
      throw NoSuchElementException_init_$Create$();
    var tmp = this;
    this.index_1 = this.index_1 - 1 | 0;
    tmp.last_1 = this.index_1;
    return this.$this_2.get_c1px32_k$(this.last_1);
  };
  function SubList(list, fromIndex, toIndex) {
    AbstractMutableList.call(this);
    this.list_1 = list;
    this.fromIndex_1 = fromIndex;
    this._size_1 = 0;
    Companion_instance_5.checkRangeIndexes_a38xj7_k$(this.fromIndex_1, toIndex, this.list_1.get_size_woubt6_k$());
    this._size_1 = toIndex - this.fromIndex_1 | 0;
  }
  protoOf(SubList).add_dl6gt3_k$ = function (index, element) {
    Companion_instance_5.checkPositionIndex_xiph8v_k$(index, this._size_1);
    this.list_1.add_dl6gt3_k$(this.fromIndex_1 + index | 0, element);
    this._size_1 = this._size_1 + 1 | 0;
  };
  protoOf(SubList).get_c1px32_k$ = function (index) {
    Companion_instance_5.checkElementIndex_r3t1bm_k$(index, this._size_1);
    return this.list_1.get_c1px32_k$(this.fromIndex_1 + index | 0);
  };
  protoOf(SubList).removeAt_6niowx_k$ = function (index) {
    Companion_instance_5.checkElementIndex_r3t1bm_k$(index, this._size_1);
    var result = this.list_1.removeAt_6niowx_k$(this.fromIndex_1 + index | 0);
    this._size_1 = this._size_1 - 1 | 0;
    return result;
  };
  protoOf(SubList).set_82063s_k$ = function (index, element) {
    Companion_instance_5.checkElementIndex_r3t1bm_k$(index, this._size_1);
    return this.list_1.set_82063s_k$(this.fromIndex_1 + index | 0, element);
  };
  protoOf(SubList).get_size_woubt6_k$ = function () {
    return this._size_1;
  };
  protoOf(SubList).checkIsMutable_h5js84_k$ = function () {
    return this.list_1.checkIsMutable_h5js84_k$();
  };
  function AbstractMutableList() {
    AbstractMutableCollection.call(this);
    this.modCount_1 = 0;
  }
  protoOf(AbstractMutableList).add_utx5q5_k$ = function (element) {
    this.checkIsMutable_h5js84_k$();
    this.add_dl6gt3_k$(this.get_size_woubt6_k$(), element);
    return true;
  };
  protoOf(AbstractMutableList).iterator_jk1svi_k$ = function () {
    return new IteratorImpl(this);
  };
  protoOf(AbstractMutableList).contains_aljjnj_k$ = function (element) {
    return this.indexOf_si1fv9_k$(element) >= 0;
  };
  protoOf(AbstractMutableList).indexOf_si1fv9_k$ = function (element) {
    var tmp$ret$1;
    $l$block: {
      // Inline function 'kotlin.collections.indexOfFirst' call
      var index = 0;
      var tmp0_iterator = this.iterator_jk1svi_k$();
      while (tmp0_iterator.hasNext_bitz1p_k$()) {
        var item = tmp0_iterator.next_20eer_k$();
        // Inline function 'kotlin.collections.AbstractMutableList.indexOf.<anonymous>' call
        if (equals(item, element)) {
          tmp$ret$1 = index;
          break $l$block;
        }
        index = index + 1 | 0;
      }
      tmp$ret$1 = -1;
    }
    return tmp$ret$1;
  };
  protoOf(AbstractMutableList).listIterator_70e65o_k$ = function (index) {
    return new ListIteratorImpl(this, index);
  };
  protoOf(AbstractMutableList).subList_xle3r2_k$ = function (fromIndex, toIndex) {
    return new SubList(this, fromIndex, toIndex);
  };
  protoOf(AbstractMutableList).equals = function (other) {
    if (other === this)
      return true;
    if (!(!(other == null) ? isInterface(other, List) : false))
      return false;
    return Companion_instance_5.orderedEquals_pczg6k_k$(this, other);
  };
  protoOf(AbstractMutableList).hashCode = function () {
    return Companion_instance_5.orderedHashCode_7x61fj_k$(this);
  };
  function AbstractMutableMap() {
    AbstractMap.call(this);
    this.keysView_1 = null;
    this.valuesView_1 = null;
  }
  protoOf(AbstractMutableMap).createKeysView_nu3fmd_k$ = function () {
    return new HashMapKeysDefault(this);
  };
  protoOf(AbstractMutableMap).createValuesView_6r85x9_k$ = function () {
    return new HashMapValuesDefault(this);
  };
  protoOf(AbstractMutableMap).get_keys_wop4xp_k$ = function () {
    var tmp0_elvis_lhs = this.keysView_1;
    var tmp;
    if (tmp0_elvis_lhs == null) {
      // Inline function 'kotlin.also' call
      var this_0 = this.createKeysView_nu3fmd_k$();
      // Inline function 'kotlin.contracts.contract' call
      // Inline function 'kotlin.collections.AbstractMutableMap.<get-keys>.<anonymous>' call
      this.keysView_1 = this_0;
      tmp = this_0;
    } else {
      tmp = tmp0_elvis_lhs;
    }
    return tmp;
  };
  protoOf(AbstractMutableMap).get_values_ksazhn_k$ = function () {
    var tmp0_elvis_lhs = this.valuesView_1;
    var tmp;
    if (tmp0_elvis_lhs == null) {
      // Inline function 'kotlin.also' call
      var this_0 = this.createValuesView_6r85x9_k$();
      // Inline function 'kotlin.contracts.contract' call
      // Inline function 'kotlin.collections.AbstractMutableMap.<get-values>.<anonymous>' call
      this.valuesView_1 = this_0;
      tmp = this_0;
    } else {
      tmp = tmp0_elvis_lhs;
    }
    return tmp;
  };
  protoOf(AbstractMutableMap).checkIsMutable_h5js84_k$ = function () {
  };
  function AbstractMutableSet() {
    AbstractMutableCollection.call(this);
  }
  protoOf(AbstractMutableSet).equals = function (other) {
    if (other === this)
      return true;
    if (!(!(other == null) ? isInterface(other, Set) : false))
      return false;
    return Companion_instance_7.setEquals_3t788x_k$(this, other);
  };
  protoOf(AbstractMutableSet).hashCode = function () {
    return Companion_instance_7.unorderedHashCode_9qpwii_k$(this);
  };
  function arrayOfUninitializedElements(capacity) {
    // Inline function 'kotlin.require' call
    // Inline function 'kotlin.contracts.contract' call
    if (!(capacity >= 0)) {
      // Inline function 'kotlin.collections.arrayOfUninitializedElements.<anonymous>' call
      var message = 'capacity must be non-negative.';
      throw IllegalArgumentException_init_$Create$_0(toString_1(message));
    }
    // Inline function 'kotlin.js.unsafeCast' call
    // Inline function 'kotlin.arrayOfNulls' call
    // Inline function 'kotlin.js.asDynamic' call
    return fillArrayVal(Array(capacity), null);
  }
  function resetAt(_this__u8e3s4, index) {
    // Inline function 'kotlin.js.unsafeCast' call
    // Inline function 'kotlin.js.asDynamic' call
    _this__u8e3s4[index] = null;
  }
  function resetRange(_this__u8e3s4, fromIndex, toIndex) {
    // Inline function 'kotlin.js.nativeFill' call
    // Inline function 'kotlin.js.asDynamic' call
    _this__u8e3s4.fill(null, fromIndex, toIndex);
  }
  function copyOfUninitializedElements(_this__u8e3s4, newSize) {
    // Inline function 'kotlin.js.unsafeCast' call
    // Inline function 'kotlin.js.asDynamic' call
    return copyOf_2(_this__u8e3s4, newSize);
  }
  function Companion() {
    Companion_instance = this;
    var tmp = this;
    // Inline function 'kotlin.also' call
    var this_0 = ArrayList_init_$Create$_0(0);
    // Inline function 'kotlin.contracts.contract' call
    // Inline function 'kotlin.collections.Companion.Empty.<anonymous>' call
    this_0.isReadOnly_1 = true;
    tmp.Empty_1 = this_0;
  }
  var Companion_instance;
  function Companion_getInstance() {
    if (Companion_instance == null)
      new Companion();
    return Companion_instance;
  }
  function ArrayList_init_$Init$($this) {
    // Inline function 'kotlin.emptyArray' call
    var tmp$ret$0 = [];
    ArrayList.call($this, tmp$ret$0);
    return $this;
  }
  function ArrayList_init_$Create$() {
    return ArrayList_init_$Init$(objectCreate(protoOf(ArrayList)));
  }
  function ArrayList_init_$Init$_0(initialCapacity, $this) {
    // Inline function 'kotlin.emptyArray' call
    var tmp$ret$0 = [];
    ArrayList.call($this, tmp$ret$0);
    // Inline function 'kotlin.require' call
    // Inline function 'kotlin.contracts.contract' call
    if (!(initialCapacity >= 0)) {
      // Inline function 'kotlin.collections.ArrayList.<init>.<anonymous>' call
      var message = 'Negative initial capacity: ' + initialCapacity;
      throw IllegalArgumentException_init_$Create$_0(toString_1(message));
    }
    return $this;
  }
  function ArrayList_init_$Create$_0(initialCapacity) {
    return ArrayList_init_$Init$_0(initialCapacity, objectCreate(protoOf(ArrayList)));
  }
  function ArrayList_init_$Init$_1(elements, $this) {
    // Inline function 'kotlin.collections.toTypedArray' call
    var tmp$ret$0 = copyToArray(elements);
    ArrayList.call($this, tmp$ret$0);
    return $this;
  }
  function ArrayList_init_$Create$_1(elements) {
    return ArrayList_init_$Init$_1(elements, objectCreate(protoOf(ArrayList)));
  }
  function increaseLength($this, amount) {
    var previous = $this.get_size_woubt6_k$();
    // Inline function 'kotlin.js.asDynamic' call
    $this.array_1.length = $this.get_size_woubt6_k$() + amount | 0;
    return previous;
  }
  function rangeCheck($this, index) {
    // Inline function 'kotlin.apply' call
    // Inline function 'kotlin.contracts.contract' call
    // Inline function 'kotlin.collections.ArrayList.rangeCheck.<anonymous>' call
    Companion_instance_5.checkElementIndex_r3t1bm_k$(index, $this.get_size_woubt6_k$());
    return index;
  }
  function insertionRangeCheck($this, index) {
    // Inline function 'kotlin.apply' call
    // Inline function 'kotlin.contracts.contract' call
    // Inline function 'kotlin.collections.ArrayList.insertionRangeCheck.<anonymous>' call
    Companion_instance_5.checkPositionIndex_xiph8v_k$(index, $this.get_size_woubt6_k$());
    return index;
  }
  function ArrayList(array) {
    Companion_getInstance();
    AbstractMutableList.call(this);
    this.array_1 = array;
    this.isReadOnly_1 = false;
  }
  protoOf(ArrayList).get_size_woubt6_k$ = function () {
    return this.array_1.length;
  };
  protoOf(ArrayList).get_c1px32_k$ = function (index) {
    var tmp = this.array_1[rangeCheck(this, index)];
    return (tmp == null ? true : !(tmp == null)) ? tmp : THROW_CCE();
  };
  protoOf(ArrayList).set_82063s_k$ = function (index, element) {
    this.checkIsMutable_h5js84_k$();
    rangeCheck(this, index);
    // Inline function 'kotlin.apply' call
    var this_0 = this.array_1[index];
    // Inline function 'kotlin.contracts.contract' call
    // Inline function 'kotlin.collections.ArrayList.set.<anonymous>' call
    this.array_1[index] = element;
    var tmp = this_0;
    return (tmp == null ? true : !(tmp == null)) ? tmp : THROW_CCE();
  };
  protoOf(ArrayList).add_utx5q5_k$ = function (element) {
    this.checkIsMutable_h5js84_k$();
    // Inline function 'kotlin.js.asDynamic' call
    this.array_1.push(element);
    this.modCount_1 = this.modCount_1 + 1 | 0;
    return true;
  };
  protoOf(ArrayList).add_dl6gt3_k$ = function (index, element) {
    this.checkIsMutable_h5js84_k$();
    // Inline function 'kotlin.js.asDynamic' call
    this.array_1.splice(insertionRangeCheck(this, index), 0, element);
    this.modCount_1 = this.modCount_1 + 1 | 0;
  };
  protoOf(ArrayList).addAll_h3ej1q_k$ = function (elements) {
    this.checkIsMutable_h5js84_k$();
    if (elements.isEmpty_y1axqb_k$())
      return false;
    var offset = increaseLength(this, elements.get_size_woubt6_k$());
    // Inline function 'kotlin.collections.forEachIndexed' call
    var index = 0;
    var tmp0_iterator = elements.iterator_jk1svi_k$();
    while (tmp0_iterator.hasNext_bitz1p_k$()) {
      var item = tmp0_iterator.next_20eer_k$();
      // Inline function 'kotlin.collections.ArrayList.addAll.<anonymous>' call
      var tmp1 = index;
      index = tmp1 + 1 | 0;
      var index_0 = checkIndexOverflow(tmp1);
      this.array_1[offset + index_0 | 0] = item;
    }
    this.modCount_1 = this.modCount_1 + 1 | 0;
    return true;
  };
  protoOf(ArrayList).removeAt_6niowx_k$ = function (index) {
    this.checkIsMutable_h5js84_k$();
    rangeCheck(this, index);
    this.modCount_1 = this.modCount_1 + 1 | 0;
    var tmp;
    if (index === get_lastIndex_1(this)) {
      // Inline function 'kotlin.js.asDynamic' call
      tmp = this.array_1.pop();
    } else {
      // Inline function 'kotlin.js.asDynamic' call
      tmp = this.array_1.splice(index, 1)[0];
    }
    return tmp;
  };
  protoOf(ArrayList).remove_cedx0m_k$ = function (element) {
    this.checkIsMutable_h5js84_k$();
    var inductionVariable = 0;
    var last = this.array_1.length - 1 | 0;
    if (inductionVariable <= last)
      do {
        var index = inductionVariable;
        inductionVariable = inductionVariable + 1 | 0;
        if (equals(this.array_1[index], element)) {
          // Inline function 'kotlin.js.asDynamic' call
          this.array_1.splice(index, 1);
          this.modCount_1 = this.modCount_1 + 1 | 0;
          return true;
        }
      }
       while (inductionVariable <= last);
    return false;
  };
  protoOf(ArrayList).clear_j9egeb_k$ = function () {
    this.checkIsMutable_h5js84_k$();
    var tmp = this;
    // Inline function 'kotlin.emptyArray' call
    tmp.array_1 = [];
    this.modCount_1 = this.modCount_1 + 1 | 0;
  };
  protoOf(ArrayList).indexOf_si1fv9_k$ = function (element) {
    return indexOf(this.array_1, element);
  };
  protoOf(ArrayList).toString = function () {
    return arrayToString(this.array_1);
  };
  protoOf(ArrayList).toArray_jjyjqa_k$ = function () {
    return [].slice.call(this.array_1);
  };
  protoOf(ArrayList).toArray = function () {
    return this.toArray_jjyjqa_k$();
  };
  protoOf(ArrayList).checkIsMutable_h5js84_k$ = function () {
    if (this.isReadOnly_1)
      throw UnsupportedOperationException_init_$Create$();
  };
  var _stableSortingIsSupported;
  function sortArray(array) {
    if (getStableSortingIsSupported()) {
      var comparison = sortArray$lambda;
      // Inline function 'kotlin.js.asDynamic' call
      array.sort(comparison);
    } else {
      // Inline function 'kotlin.js.unsafeCast' call
      // Inline function 'kotlin.js.asDynamic' call
      mergeSort(array, 0, get_lastIndex_0(array), naturalOrder());
    }
  }
  function sortArrayWith(array, comparator) {
    if (getStableSortingIsSupported()) {
      var comparison = sortArrayWith$lambda(comparator);
      // Inline function 'kotlin.js.asDynamic' call
      array.sort(comparison);
    } else {
      // Inline function 'kotlin.js.unsafeCast' call
      // Inline function 'kotlin.js.asDynamic' call
      mergeSort(array, 0, get_lastIndex_0(array), comparator);
    }
  }
  function getStableSortingIsSupported() {
    var tmp0_safe_receiver = _stableSortingIsSupported;
    if (tmp0_safe_receiver == null)
      null;
    else {
      // Inline function 'kotlin.let' call
      // Inline function 'kotlin.contracts.contract' call
      return tmp0_safe_receiver;
    }
    _stableSortingIsSupported = false;
    // Inline function 'kotlin.js.unsafeCast' call
    var array = [];
    var inductionVariable = 0;
    if (inductionVariable < 600)
      do {
        var index = inductionVariable;
        inductionVariable = inductionVariable + 1 | 0;
        // Inline function 'kotlin.js.asDynamic' call
        array.push(index);
      }
       while (inductionVariable < 600);
    var comparison = getStableSortingIsSupported$lambda;
    // Inline function 'kotlin.js.asDynamic' call
    array.sort(comparison);
    var inductionVariable_0 = 1;
    var last = array.length;
    if (inductionVariable_0 < last)
      do {
        var index_0 = inductionVariable_0;
        inductionVariable_0 = inductionVariable_0 + 1 | 0;
        var a = array[index_0 - 1 | 0];
        var b = array[index_0];
        if ((a & 3) === (b & 3) ? a >= b : false)
          return false;
      }
       while (inductionVariable_0 < last);
    _stableSortingIsSupported = true;
    return true;
  }
  function mergeSort(array, start, endInclusive, comparator) {
    // Inline function 'kotlin.js.unsafeCast' call
    // Inline function 'kotlin.arrayOfNulls' call
    var size = array.length;
    // Inline function 'kotlin.js.asDynamic' call
    var buffer = fillArrayVal(Array(size), null);
    var result = mergeSort_0(array, buffer, start, endInclusive, comparator);
    if (!(result === array)) {
      var inductionVariable = start;
      if (inductionVariable <= endInclusive)
        do {
          var i = inductionVariable;
          inductionVariable = inductionVariable + 1 | 0;
          array[i] = result[i];
        }
         while (!(i === endInclusive));
    }
  }
  function mergeSort_0(array, buffer, start, end, comparator) {
    if (start === end) {
      return array;
    }
    var median = (start + end | 0) / 2 | 0;
    var left = mergeSort_0(array, buffer, start, median, comparator);
    var right = mergeSort_0(array, buffer, median + 1 | 0, end, comparator);
    var target = left === buffer ? array : buffer;
    var leftIndex = start;
    var rightIndex = median + 1 | 0;
    var inductionVariable = start;
    if (inductionVariable <= end)
      do {
        var i = inductionVariable;
        inductionVariable = inductionVariable + 1 | 0;
        if (leftIndex <= median ? rightIndex <= end : false) {
          var leftValue = left[leftIndex];
          var rightValue = right[rightIndex];
          if (comparator.compare(leftValue, rightValue) <= 0) {
            target[i] = leftValue;
            leftIndex = leftIndex + 1 | 0;
          } else {
            target[i] = rightValue;
            rightIndex = rightIndex + 1 | 0;
          }
        } else if (leftIndex <= median) {
          target[i] = left[leftIndex];
          leftIndex = leftIndex + 1 | 0;
        } else {
          target[i] = right[rightIndex];
          rightIndex = rightIndex + 1 | 0;
        }
      }
       while (!(i === end));
    return target;
  }
  function sortArray$lambda(a, b) {
    return compareTo(a, b);
  }
  function sortArrayWith$lambda($comparator) {
    return function (a, b) {
      return $comparator.compare(a, b);
    };
  }
  function getStableSortingIsSupported$lambda(a, b) {
    return (a & 3) - (b & 3) | 0;
  }
  function HashMap_init_$Init$(internalMap, $this) {
    AbstractMutableMap.call($this);
    HashMap.call($this);
    $this.internalMap_1 = internalMap;
    return $this;
  }
  function HashMap_init_$Init$_0($this) {
    HashMap_init_$Init$(InternalHashMap_init_$Create$(), $this);
    return $this;
  }
  function HashMap_init_$Create$() {
    return HashMap_init_$Init$_0(objectCreate(protoOf(HashMap)));
  }
  function HashMap_init_$Init$_1(initialCapacity, loadFactor, $this) {
    HashMap_init_$Init$(InternalHashMap_init_$Create$_1(initialCapacity, loadFactor), $this);
    return $this;
  }
  function HashMap_init_$Init$_2(initialCapacity, $this) {
    HashMap_init_$Init$_1(initialCapacity, 1.0, $this);
    return $this;
  }
  function HashMap_init_$Create$_0(initialCapacity) {
    return HashMap_init_$Init$_2(initialCapacity, objectCreate(protoOf(HashMap)));
  }
  protoOf(HashMap).clear_j9egeb_k$ = function () {
    this.internalMap_1.clear_j9egeb_k$();
  };
  protoOf(HashMap).containsKey_aw81wo_k$ = function (key) {
    return this.internalMap_1.contains_vbgn2f_k$(key);
  };
  protoOf(HashMap).containsValue_yf2ykl_k$ = function (value) {
    return this.internalMap_1.containsValue_yf2ykl_k$(value);
  };
  protoOf(HashMap).createKeysView_nu3fmd_k$ = function () {
    return new HashMapKeys(this.internalMap_1);
  };
  protoOf(HashMap).createValuesView_6r85x9_k$ = function () {
    return new HashMapValues(this.internalMap_1);
  };
  protoOf(HashMap).get_entries_p20ztl_k$ = function () {
    var tmp0_elvis_lhs = this.entriesView_1;
    var tmp;
    if (tmp0_elvis_lhs == null) {
      // Inline function 'kotlin.also' call
      var this_0 = new HashMapEntrySet(this.internalMap_1);
      // Inline function 'kotlin.contracts.contract' call
      // Inline function 'kotlin.collections.HashMap.<get-entries>.<anonymous>' call
      this.entriesView_1 = this_0;
      tmp = this_0;
    } else {
      tmp = tmp0_elvis_lhs;
    }
    return tmp;
  };
  protoOf(HashMap).get_wei43m_k$ = function (key) {
    return this.internalMap_1.get_wei43m_k$(key);
  };
  protoOf(HashMap).put_4fpzoq_k$ = function (key, value) {
    return this.internalMap_1.put_4fpzoq_k$(key, value);
  };
  protoOf(HashMap).remove_gppy8k_k$ = function (key) {
    return this.internalMap_1.remove_gppy8k_k$(key);
  };
  protoOf(HashMap).get_size_woubt6_k$ = function () {
    return this.internalMap_1.get_size_woubt6_k$();
  };
  function HashMap() {
    this.entriesView_1 = null;
  }
  function HashMapKeys(backing) {
    AbstractMutableSet.call(this);
    this.backing_1 = backing;
  }
  protoOf(HashMapKeys).get_size_woubt6_k$ = function () {
    return this.backing_1.get_size_woubt6_k$();
  };
  protoOf(HashMapKeys).isEmpty_y1axqb_k$ = function () {
    return this.backing_1.get_size_woubt6_k$() === 0;
  };
  protoOf(HashMapKeys).contains_aljjnj_k$ = function (element) {
    return this.backing_1.contains_vbgn2f_k$(element);
  };
  protoOf(HashMapKeys).add_utx5q5_k$ = function (element) {
    throw UnsupportedOperationException_init_$Create$();
  };
  protoOf(HashMapKeys).addAll_h3ej1q_k$ = function (elements) {
    throw UnsupportedOperationException_init_$Create$();
  };
  protoOf(HashMapKeys).iterator_jk1svi_k$ = function () {
    return this.backing_1.keysIterator_mjslfm_k$();
  };
  protoOf(HashMapKeys).checkIsMutable_h5js84_k$ = function () {
    return this.backing_1.checkIsMutable_h5js84_k$();
  };
  function HashMapValues(backing) {
    AbstractMutableCollection.call(this);
    this.backing_1 = backing;
  }
  protoOf(HashMapValues).get_size_woubt6_k$ = function () {
    return this.backing_1.get_size_woubt6_k$();
  };
  protoOf(HashMapValues).isEmpty_y1axqb_k$ = function () {
    return this.backing_1.get_size_woubt6_k$() === 0;
  };
  protoOf(HashMapValues).contains_m22g8e_k$ = function (element) {
    return this.backing_1.containsValue_yf2ykl_k$(element);
  };
  protoOf(HashMapValues).contains_aljjnj_k$ = function (element) {
    if (!(element == null ? true : !(element == null)))
      return false;
    return this.contains_m22g8e_k$((element == null ? true : !(element == null)) ? element : THROW_CCE());
  };
  protoOf(HashMapValues).add_sqnzo4_k$ = function (element) {
    throw UnsupportedOperationException_init_$Create$();
  };
  protoOf(HashMapValues).add_utx5q5_k$ = function (element) {
    return this.add_sqnzo4_k$((element == null ? true : !(element == null)) ? element : THROW_CCE());
  };
  protoOf(HashMapValues).addAll_h3ejgd_k$ = function (elements) {
    throw UnsupportedOperationException_init_$Create$();
  };
  protoOf(HashMapValues).addAll_h3ej1q_k$ = function (elements) {
    return this.addAll_h3ejgd_k$(elements);
  };
  protoOf(HashMapValues).iterator_jk1svi_k$ = function () {
    return this.backing_1.valuesIterator_3ptos0_k$();
  };
  protoOf(HashMapValues).checkIsMutable_h5js84_k$ = function () {
    return this.backing_1.checkIsMutable_h5js84_k$();
  };
  function HashMapEntrySet(backing) {
    HashMapEntrySetBase.call(this, backing);
  }
  protoOf(HashMapEntrySet).iterator_jk1svi_k$ = function () {
    return this.backing_1.entriesIterator_or017i_k$();
  };
  function HashMapEntrySetBase(backing) {
    AbstractMutableSet.call(this);
    this.backing_1 = backing;
  }
  protoOf(HashMapEntrySetBase).get_size_woubt6_k$ = function () {
    return this.backing_1.get_size_woubt6_k$();
  };
  protoOf(HashMapEntrySetBase).isEmpty_y1axqb_k$ = function () {
    return this.backing_1.get_size_woubt6_k$() === 0;
  };
  protoOf(HashMapEntrySetBase).contains_pftbw2_k$ = function (element) {
    return this.backing_1.containsEntry_jg6xfi_k$(element);
  };
  protoOf(HashMapEntrySetBase).contains_aljjnj_k$ = function (element) {
    if (!(!(element == null) ? isInterface(element, Entry) : false))
      return false;
    return this.contains_pftbw2_k$((!(element == null) ? isInterface(element, Entry) : false) ? element : THROW_CCE());
  };
  protoOf(HashMapEntrySetBase).add_k8z7xs_k$ = function (element) {
    throw UnsupportedOperationException_init_$Create$();
  };
  protoOf(HashMapEntrySetBase).add_utx5q5_k$ = function (element) {
    return this.add_k8z7xs_k$((!(element == null) ? isInterface(element, Entry) : false) ? element : THROW_CCE());
  };
  protoOf(HashMapEntrySetBase).addAll_h3ej1q_k$ = function (elements) {
    throw UnsupportedOperationException_init_$Create$();
  };
  protoOf(HashMapEntrySetBase).containsAll_bwkf3g_k$ = function (elements) {
    return this.backing_1.containsAllEntries_m9iqdx_k$(elements);
  };
  protoOf(HashMapEntrySetBase).checkIsMutable_h5js84_k$ = function () {
    return this.backing_1.checkIsMutable_h5js84_k$();
  };
  function HashMapKeysDefault$iterator$1($entryIterator) {
    this.$entryIterator_1 = $entryIterator;
  }
  protoOf(HashMapKeysDefault$iterator$1).hasNext_bitz1p_k$ = function () {
    return this.$entryIterator_1.hasNext_bitz1p_k$();
  };
  protoOf(HashMapKeysDefault$iterator$1).next_20eer_k$ = function () {
    return this.$entryIterator_1.next_20eer_k$().get_key_18j28a_k$();
  };
  protoOf(HashMapKeysDefault$iterator$1).remove_ldkf9o_k$ = function () {
    return this.$entryIterator_1.remove_ldkf9o_k$();
  };
  function HashMapKeysDefault(backingMap) {
    AbstractMutableSet.call(this);
    this.backingMap_1 = backingMap;
  }
  protoOf(HashMapKeysDefault).add_b330zt_k$ = function (element) {
    throw UnsupportedOperationException_init_$Create$_0('Add is not supported on keys');
  };
  protoOf(HashMapKeysDefault).add_utx5q5_k$ = function (element) {
    return this.add_b330zt_k$((element == null ? true : !(element == null)) ? element : THROW_CCE());
  };
  protoOf(HashMapKeysDefault).contains_vbgn2f_k$ = function (element) {
    return this.backingMap_1.containsKey_aw81wo_k$(element);
  };
  protoOf(HashMapKeysDefault).contains_aljjnj_k$ = function (element) {
    if (!(element == null ? true : !(element == null)))
      return false;
    return this.contains_vbgn2f_k$((element == null ? true : !(element == null)) ? element : THROW_CCE());
  };
  protoOf(HashMapKeysDefault).iterator_jk1svi_k$ = function () {
    var entryIterator = this.backingMap_1.get_entries_p20ztl_k$().iterator_jk1svi_k$();
    return new HashMapKeysDefault$iterator$1(entryIterator);
  };
  protoOf(HashMapKeysDefault).get_size_woubt6_k$ = function () {
    return this.backingMap_1.get_size_woubt6_k$();
  };
  protoOf(HashMapKeysDefault).checkIsMutable_h5js84_k$ = function () {
    return this.backingMap_1.checkIsMutable_h5js84_k$();
  };
  function HashMapValuesDefault$iterator$1($entryIterator) {
    this.$entryIterator_1 = $entryIterator;
  }
  protoOf(HashMapValuesDefault$iterator$1).hasNext_bitz1p_k$ = function () {
    return this.$entryIterator_1.hasNext_bitz1p_k$();
  };
  protoOf(HashMapValuesDefault$iterator$1).next_20eer_k$ = function () {
    return this.$entryIterator_1.next_20eer_k$().get_value_j01efc_k$();
  };
  protoOf(HashMapValuesDefault$iterator$1).remove_ldkf9o_k$ = function () {
    return this.$entryIterator_1.remove_ldkf9o_k$();
  };
  function HashMapValuesDefault(backingMap) {
    AbstractMutableCollection.call(this);
    this.backingMap_1 = backingMap;
  }
  protoOf(HashMapValuesDefault).add_sqnzo4_k$ = function (element) {
    throw UnsupportedOperationException_init_$Create$_0('Add is not supported on values');
  };
  protoOf(HashMapValuesDefault).add_utx5q5_k$ = function (element) {
    return this.add_sqnzo4_k$((element == null ? true : !(element == null)) ? element : THROW_CCE());
  };
  protoOf(HashMapValuesDefault).contains_m22g8e_k$ = function (element) {
    return this.backingMap_1.containsValue_yf2ykl_k$(element);
  };
  protoOf(HashMapValuesDefault).contains_aljjnj_k$ = function (element) {
    if (!(element == null ? true : !(element == null)))
      return false;
    return this.contains_m22g8e_k$((element == null ? true : !(element == null)) ? element : THROW_CCE());
  };
  protoOf(HashMapValuesDefault).iterator_jk1svi_k$ = function () {
    var entryIterator = this.backingMap_1.get_entries_p20ztl_k$().iterator_jk1svi_k$();
    return new HashMapValuesDefault$iterator$1(entryIterator);
  };
  protoOf(HashMapValuesDefault).get_size_woubt6_k$ = function () {
    return this.backingMap_1.get_size_woubt6_k$();
  };
  protoOf(HashMapValuesDefault).checkIsMutable_h5js84_k$ = function () {
    return this.backingMap_1.checkIsMutable_h5js84_k$();
  };
  function HashSet_init_$Init$(map, $this) {
    AbstractMutableSet.call($this);
    HashSet.call($this);
    $this.internalMap_1 = map;
    return $this;
  }
  function HashSet_init_$Init$_0($this) {
    HashSet_init_$Init$(InternalHashMap_init_$Create$(), $this);
    return $this;
  }
  function HashSet_init_$Create$() {
    return HashSet_init_$Init$_0(objectCreate(protoOf(HashSet)));
  }
  function HashSet_init_$Init$_1(elements, $this) {
    HashSet_init_$Init$(InternalHashMap_init_$Create$_0(elements.get_size_woubt6_k$()), $this);
    var tmp0_iterator = elements.iterator_jk1svi_k$();
    while (tmp0_iterator.hasNext_bitz1p_k$()) {
      var element = tmp0_iterator.next_20eer_k$();
      $this.internalMap_1.put_4fpzoq_k$(element, true);
    }
    return $this;
  }
  function HashSet_init_$Init$_2(initialCapacity, loadFactor, $this) {
    HashSet_init_$Init$(InternalHashMap_init_$Create$_1(initialCapacity, loadFactor), $this);
    return $this;
  }
  function HashSet_init_$Init$_3(initialCapacity, $this) {
    HashSet_init_$Init$_2(initialCapacity, 1.0, $this);
    return $this;
  }
  function HashSet_init_$Create$_0(initialCapacity) {
    return HashSet_init_$Init$_3(initialCapacity, objectCreate(protoOf(HashSet)));
  }
  protoOf(HashSet).add_utx5q5_k$ = function (element) {
    return this.internalMap_1.put_4fpzoq_k$(element, true) == null;
  };
  protoOf(HashSet).contains_aljjnj_k$ = function (element) {
    return this.internalMap_1.contains_vbgn2f_k$(element);
  };
  protoOf(HashSet).isEmpty_y1axqb_k$ = function () {
    return this.internalMap_1.get_size_woubt6_k$() === 0;
  };
  protoOf(HashSet).iterator_jk1svi_k$ = function () {
    return this.internalMap_1.keysIterator_mjslfm_k$();
  };
  protoOf(HashSet).remove_cedx0m_k$ = function (element) {
    return !(this.internalMap_1.remove_gppy8k_k$(element) == null);
  };
  protoOf(HashSet).get_size_woubt6_k$ = function () {
    return this.internalMap_1.get_size_woubt6_k$();
  };
  function HashSet() {
  }
  function computeHashSize($this, capacity) {
    return takeHighestOneBit(imul(coerceAtLeast(capacity, 1), 3));
  }
  function computeShift($this, hashSize) {
    // Inline function 'kotlin.countLeadingZeroBits' call
    return clz32(hashSize) + 1 | 0;
  }
  function InternalHashMap_init_$Init$($this) {
    InternalHashMap_init_$Init$_0(8, $this);
    return $this;
  }
  function InternalHashMap_init_$Create$() {
    return InternalHashMap_init_$Init$(objectCreate(protoOf(InternalHashMap)));
  }
  function InternalHashMap_init_$Init$_0(initialCapacity, $this) {
    InternalHashMap.call($this, arrayOfUninitializedElements(initialCapacity), null, new Int32Array(initialCapacity), new Int32Array(computeHashSize(Companion_instance_0, initialCapacity)), 2, 0);
    return $this;
  }
  function InternalHashMap_init_$Create$_0(initialCapacity) {
    return InternalHashMap_init_$Init$_0(initialCapacity, objectCreate(protoOf(InternalHashMap)));
  }
  function InternalHashMap_init_$Init$_1(initialCapacity, loadFactor, $this) {
    InternalHashMap_init_$Init$_0(initialCapacity, $this);
    // Inline function 'kotlin.require' call
    // Inline function 'kotlin.contracts.contract' call
    if (!(loadFactor > 0.0)) {
      // Inline function 'kotlin.collections.InternalHashMap.<init>.<anonymous>' call
      var message = 'Non-positive load factor: ' + loadFactor;
      throw IllegalArgumentException_init_$Create$_0(toString_1(message));
    }
    return $this;
  }
  function InternalHashMap_init_$Create$_1(initialCapacity, loadFactor) {
    return InternalHashMap_init_$Init$_1(initialCapacity, loadFactor, objectCreate(protoOf(InternalHashMap)));
  }
  function _get_capacity__a9k9f3($this) {
    return $this.keysArray_1.length;
  }
  function _get_hashSize__tftcho($this) {
    return $this.hashArray_1.length;
  }
  function registerModification($this) {
    $this.modCount_1 = $this.modCount_1 + 1 | 0;
  }
  function ensureExtraCapacity($this, n) {
    if (shouldCompact($this, n)) {
      rehash($this, _get_hashSize__tftcho($this));
    } else {
      ensureCapacity($this, $this.length_1 + n | 0);
    }
  }
  function shouldCompact($this, extraCapacity) {
    var spareCapacity = _get_capacity__a9k9f3($this) - $this.length_1 | 0;
    var gaps = $this.length_1 - $this.get_size_woubt6_k$() | 0;
    return (spareCapacity < extraCapacity ? (gaps + spareCapacity | 0) >= extraCapacity : false) ? gaps >= (_get_capacity__a9k9f3($this) / 4 | 0) : false;
  }
  function ensureCapacity($this, minCapacity) {
    if (minCapacity < 0)
      throw RuntimeException_init_$Create$_0('too many elements');
    if (minCapacity > _get_capacity__a9k9f3($this)) {
      var newSize = Companion_instance_5.newCapacity_jl318a_k$(_get_capacity__a9k9f3($this), minCapacity);
      $this.keysArray_1 = copyOfUninitializedElements($this.keysArray_1, newSize);
      var tmp = $this;
      var tmp0_safe_receiver = $this.valuesArray_1;
      tmp.valuesArray_1 = tmp0_safe_receiver == null ? null : copyOfUninitializedElements(tmp0_safe_receiver, newSize);
      $this.presenceArray_1 = copyOf_1($this.presenceArray_1, newSize);
      var newHashSize = computeHashSize(Companion_instance_0, newSize);
      if (newHashSize > _get_hashSize__tftcho($this)) {
        rehash($this, newHashSize);
      }
    }
  }
  function allocateValuesArray($this) {
    var curValuesArray = $this.valuesArray_1;
    if (!(curValuesArray == null))
      return curValuesArray;
    var newValuesArray = arrayOfUninitializedElements(_get_capacity__a9k9f3($this));
    $this.valuesArray_1 = newValuesArray;
    return newValuesArray;
  }
  function hash($this, key) {
    return key == null ? 0 : imul(hashCode(key), -1640531527) >>> $this.hashShift_1 | 0;
  }
  function compact($this) {
    var i = 0;
    var j = 0;
    var valuesArray = $this.valuesArray_1;
    while (i < $this.length_1) {
      if ($this.presenceArray_1[i] >= 0) {
        $this.keysArray_1[j] = $this.keysArray_1[i];
        if (!(valuesArray == null)) {
          valuesArray[j] = valuesArray[i];
        }
        j = j + 1 | 0;
      }
      i = i + 1 | 0;
    }
    resetRange($this.keysArray_1, j, $this.length_1);
    if (valuesArray == null)
      null;
    else {
      resetRange(valuesArray, j, $this.length_1);
    }
    $this.length_1 = j;
  }
  function rehash($this, newHashSize) {
    registerModification($this);
    if ($this.length_1 > $this._size_1) {
      compact($this);
    }
    if (!(newHashSize === _get_hashSize__tftcho($this))) {
      $this.hashArray_1 = new Int32Array(newHashSize);
      $this.hashShift_1 = computeShift(Companion_instance_0, newHashSize);
    } else {
      fill($this.hashArray_1, 0, 0, _get_hashSize__tftcho($this));
    }
    var i = 0;
    while (i < $this.length_1) {
      var tmp0 = i;
      i = tmp0 + 1 | 0;
      if (!putRehash($this, tmp0)) {
        throw IllegalStateException_init_$Create$_0('This cannot happen with fixed magic multiplier and grow-only hash array. Have object hashCodes changed?');
      }
    }
  }
  function putRehash($this, i) {
    var hash_0 = hash($this, $this.keysArray_1[i]);
    var probesLeft = $this.maxProbeDistance_1;
    while (true) {
      var index = $this.hashArray_1[hash_0];
      if (index === 0) {
        $this.hashArray_1[hash_0] = i + 1 | 0;
        $this.presenceArray_1[i] = hash_0;
        return true;
      }
      probesLeft = probesLeft - 1 | 0;
      if (probesLeft < 0)
        return false;
      var tmp0 = hash_0;
      hash_0 = tmp0 - 1 | 0;
      if (tmp0 === 0)
        hash_0 = _get_hashSize__tftcho($this) - 1 | 0;
    }
  }
  function findKey($this, key) {
    var hash_0 = hash($this, key);
    var probesLeft = $this.maxProbeDistance_1;
    while (true) {
      var index = $this.hashArray_1[hash_0];
      if (index === 0)
        return -1;
      if (index > 0 ? equals($this.keysArray_1[index - 1 | 0], key) : false)
        return index - 1 | 0;
      probesLeft = probesLeft - 1 | 0;
      if (probesLeft < 0)
        return -1;
      var tmp0 = hash_0;
      hash_0 = tmp0 - 1 | 0;
      if (tmp0 === 0)
        hash_0 = _get_hashSize__tftcho($this) - 1 | 0;
    }
  }
  function findValue($this, value) {
    var i = $this.length_1;
    $l$loop: while (true) {
      i = i - 1 | 0;
      if (!(i >= 0)) {
        break $l$loop;
      }
      if ($this.presenceArray_1[i] >= 0 ? equals(ensureNotNull($this.valuesArray_1)[i], value) : false)
        return i;
    }
    return -1;
  }
  function addKey($this, key) {
    $this.checkIsMutable_h5js84_k$();
    retry: while (true) {
      var hash_0 = hash($this, key);
      var tentativeMaxProbeDistance = coerceAtMost(imul($this.maxProbeDistance_1, 2), _get_hashSize__tftcho($this) / 2 | 0);
      var probeDistance = 0;
      while (true) {
        var index = $this.hashArray_1[hash_0];
        if (index <= 0) {
          if ($this.length_1 >= _get_capacity__a9k9f3($this)) {
            ensureExtraCapacity($this, 1);
            continue retry;
          }
          var tmp1 = $this.length_1;
          $this.length_1 = tmp1 + 1 | 0;
          var putIndex = tmp1;
          $this.keysArray_1[putIndex] = key;
          $this.presenceArray_1[putIndex] = hash_0;
          $this.hashArray_1[hash_0] = putIndex + 1 | 0;
          $this._size_1 = $this._size_1 + 1 | 0;
          registerModification($this);
          if (probeDistance > $this.maxProbeDistance_1)
            $this.maxProbeDistance_1 = probeDistance;
          return putIndex;
        }
        if (equals($this.keysArray_1[index - 1 | 0], key)) {
          return -index | 0;
        }
        probeDistance = probeDistance + 1 | 0;
        if (probeDistance > tentativeMaxProbeDistance) {
          rehash($this, imul(_get_hashSize__tftcho($this), 2));
          continue retry;
        }
        var tmp4 = hash_0;
        hash_0 = tmp4 - 1 | 0;
        if (tmp4 === 0)
          hash_0 = _get_hashSize__tftcho($this) - 1 | 0;
      }
    }
  }
  function removeKey($this, key) {
    $this.checkIsMutable_h5js84_k$();
    var index = findKey($this, key);
    if (index < 0)
      return -1;
    removeKeyAt($this, index);
    return index;
  }
  function removeKeyAt($this, index) {
    resetAt($this.keysArray_1, index);
    removeHashAt($this, $this.presenceArray_1[index]);
    $this.presenceArray_1[index] = -1;
    $this._size_1 = $this._size_1 - 1 | 0;
    registerModification($this);
  }
  function removeHashAt($this, removedHash) {
    var hash_0 = removedHash;
    var hole = removedHash;
    var probeDistance = 0;
    var patchAttemptsLeft = coerceAtMost(imul($this.maxProbeDistance_1, 2), _get_hashSize__tftcho($this) / 2 | 0);
    while (true) {
      var tmp0 = hash_0;
      hash_0 = tmp0 - 1 | 0;
      if (tmp0 === 0)
        hash_0 = _get_hashSize__tftcho($this) - 1 | 0;
      probeDistance = probeDistance + 1 | 0;
      if (probeDistance > $this.maxProbeDistance_1) {
        $this.hashArray_1[hole] = 0;
        return Unit_instance;
      }
      var index = $this.hashArray_1[hash_0];
      if (index === 0) {
        $this.hashArray_1[hole] = 0;
        return Unit_instance;
      }
      if (index < 0) {
        $this.hashArray_1[hole] = -1;
        hole = hash_0;
        probeDistance = 0;
      } else {
        var otherHash = hash($this, $this.keysArray_1[index - 1 | 0]);
        if (((otherHash - hash_0 | 0) & (_get_hashSize__tftcho($this) - 1 | 0)) >= probeDistance) {
          $this.hashArray_1[hole] = index;
          $this.presenceArray_1[index - 1 | 0] = hole;
          hole = hash_0;
          probeDistance = 0;
        }
      }
      patchAttemptsLeft = patchAttemptsLeft - 1 | 0;
      if (patchAttemptsLeft < 0) {
        $this.hashArray_1[hole] = -1;
        return Unit_instance;
      }
    }
  }
  function contentEquals($this, other) {
    return $this._size_1 === other.get_size_woubt6_k$() ? $this.containsAllEntries_m9iqdx_k$(other.get_entries_p20ztl_k$()) : false;
  }
  function Companion_0() {
    this.MAGIC_1 = -1640531527;
    this.INITIAL_CAPACITY_1 = 8;
    this.INITIAL_MAX_PROBE_DISTANCE_1 = 2;
    this.TOMBSTONE_1 = -1;
  }
  var Companion_instance_0;
  function Companion_getInstance_0() {
    return Companion_instance_0;
  }
  function Itr(map) {
    this.map_1 = map;
    this.index_1 = 0;
    this.lastIndex_1 = -1;
    this.expectedModCount_1 = this.map_1.modCount_1;
    this.initNext_95pjyr_k$();
  }
  protoOf(Itr).initNext_95pjyr_k$ = function () {
    while (this.index_1 < this.map_1.length_1 ? this.map_1.presenceArray_1[this.index_1] < 0 : false) {
      this.index_1 = this.index_1 + 1 | 0;
    }
  };
  protoOf(Itr).hasNext_bitz1p_k$ = function () {
    return this.index_1 < this.map_1.length_1;
  };
  protoOf(Itr).remove_ldkf9o_k$ = function () {
    this.checkForComodification_ue3neh_k$();
    // Inline function 'kotlin.check' call
    // Inline function 'kotlin.contracts.contract' call
    if (!!(this.lastIndex_1 === -1)) {
      // Inline function 'kotlin.collections.Itr.remove.<anonymous>' call
      var message = 'Call next() before removing element from the iterator.';
      throw IllegalStateException_init_$Create$_0(toString_1(message));
    }
    this.map_1.checkIsMutable_h5js84_k$();
    removeKeyAt(this.map_1, this.lastIndex_1);
    this.lastIndex_1 = -1;
    this.expectedModCount_1 = this.map_1.modCount_1;
  };
  protoOf(Itr).checkForComodification_ue3neh_k$ = function () {
    if (!(this.map_1.modCount_1 === this.expectedModCount_1))
      throw ConcurrentModificationException_init_$Create$();
  };
  function KeysItr(map) {
    Itr.call(this, map);
  }
  protoOf(KeysItr).next_20eer_k$ = function () {
    this.checkForComodification_ue3neh_k$();
    if (this.index_1 >= this.map_1.length_1)
      throw NoSuchElementException_init_$Create$();
    var tmp = this;
    var tmp1 = this.index_1;
    this.index_1 = tmp1 + 1 | 0;
    tmp.lastIndex_1 = tmp1;
    var result = this.map_1.keysArray_1[this.lastIndex_1];
    this.initNext_95pjyr_k$();
    return result;
  };
  function ValuesItr(map) {
    Itr.call(this, map);
  }
  protoOf(ValuesItr).next_20eer_k$ = function () {
    this.checkForComodification_ue3neh_k$();
    if (this.index_1 >= this.map_1.length_1)
      throw NoSuchElementException_init_$Create$();
    var tmp = this;
    var tmp1 = this.index_1;
    this.index_1 = tmp1 + 1 | 0;
    tmp.lastIndex_1 = tmp1;
    var result = ensureNotNull(this.map_1.valuesArray_1)[this.lastIndex_1];
    this.initNext_95pjyr_k$();
    return result;
  };
  function EntriesItr(map) {
    Itr.call(this, map);
  }
  protoOf(EntriesItr).next_20eer_k$ = function () {
    this.checkForComodification_ue3neh_k$();
    if (this.index_1 >= this.map_1.length_1)
      throw NoSuchElementException_init_$Create$();
    var tmp = this;
    var tmp1 = this.index_1;
    this.index_1 = tmp1 + 1 | 0;
    tmp.lastIndex_1 = tmp1;
    var result = new EntryRef(this.map_1, this.lastIndex_1);
    this.initNext_95pjyr_k$();
    return result;
  };
  protoOf(EntriesItr).nextHashCode_esvjde_k$ = function () {
    if (this.index_1 >= this.map_1.length_1)
      throw NoSuchElementException_init_$Create$();
    var tmp = this;
    var tmp1 = this.index_1;
    this.index_1 = tmp1 + 1 | 0;
    tmp.lastIndex_1 = tmp1;
    // Inline function 'kotlin.hashCode' call
    var tmp0_safe_receiver = this.map_1.keysArray_1[this.lastIndex_1];
    var tmp1_elvis_lhs = tmp0_safe_receiver == null ? null : hashCode(tmp0_safe_receiver);
    var tmp_0 = tmp1_elvis_lhs == null ? 0 : tmp1_elvis_lhs;
    // Inline function 'kotlin.hashCode' call
    var tmp0_safe_receiver_0 = ensureNotNull(this.map_1.valuesArray_1)[this.lastIndex_1];
    var tmp1_elvis_lhs_0 = tmp0_safe_receiver_0 == null ? null : hashCode(tmp0_safe_receiver_0);
    var result = tmp_0 ^ (tmp1_elvis_lhs_0 == null ? 0 : tmp1_elvis_lhs_0);
    this.initNext_95pjyr_k$();
    return result;
  };
  protoOf(EntriesItr).nextAppendString_konuli_k$ = function (sb) {
    if (this.index_1 >= this.map_1.length_1)
      throw NoSuchElementException_init_$Create$();
    var tmp = this;
    var tmp1 = this.index_1;
    this.index_1 = tmp1 + 1 | 0;
    tmp.lastIndex_1 = tmp1;
    var key = this.map_1.keysArray_1[this.lastIndex_1];
    if (equals(key, this.map_1)) {
      sb.append_22ad7x_k$('(this Map)');
    } else {
      sb.append_t8pm91_k$(key);
    }
    sb.append_58al37_k$(_Char___init__impl__6a9atx(61));
    var value = ensureNotNull(this.map_1.valuesArray_1)[this.lastIndex_1];
    if (equals(value, this.map_1)) {
      sb.append_22ad7x_k$('(this Map)');
    } else {
      sb.append_t8pm91_k$(value);
    }
    this.initNext_95pjyr_k$();
  };
  function EntryRef(map, index) {
    this.map_1 = map;
    this.index_1 = index;
  }
  protoOf(EntryRef).get_key_18j28a_k$ = function () {
    return this.map_1.keysArray_1[this.index_1];
  };
  protoOf(EntryRef).get_value_j01efc_k$ = function () {
    return ensureNotNull(this.map_1.valuesArray_1)[this.index_1];
  };
  protoOf(EntryRef).equals = function (other) {
    var tmp;
    var tmp_0;
    if (!(other == null) ? isInterface(other, Entry) : false) {
      tmp_0 = equals(other.get_key_18j28a_k$(), this.get_key_18j28a_k$());
    } else {
      tmp_0 = false;
    }
    if (tmp_0) {
      tmp = equals(other.get_value_j01efc_k$(), this.get_value_j01efc_k$());
    } else {
      tmp = false;
    }
    return tmp;
  };
  protoOf(EntryRef).hashCode = function () {
    // Inline function 'kotlin.hashCode' call
    var tmp0_safe_receiver = this.get_key_18j28a_k$();
    var tmp1_elvis_lhs = tmp0_safe_receiver == null ? null : hashCode(tmp0_safe_receiver);
    var tmp = tmp1_elvis_lhs == null ? 0 : tmp1_elvis_lhs;
    // Inline function 'kotlin.hashCode' call
    var tmp0_safe_receiver_0 = this.get_value_j01efc_k$();
    var tmp1_elvis_lhs_0 = tmp0_safe_receiver_0 == null ? null : hashCode(tmp0_safe_receiver_0);
    return tmp ^ (tmp1_elvis_lhs_0 == null ? 0 : tmp1_elvis_lhs_0);
  };
  protoOf(EntryRef).toString = function () {
    return '' + this.get_key_18j28a_k$() + '=' + this.get_value_j01efc_k$();
  };
  function InternalHashMap(keysArray, valuesArray, presenceArray, hashArray, maxProbeDistance, length) {
    this.keysArray_1 = keysArray;
    this.valuesArray_1 = valuesArray;
    this.presenceArray_1 = presenceArray;
    this.hashArray_1 = hashArray;
    this.maxProbeDistance_1 = maxProbeDistance;
    this.length_1 = length;
    this.hashShift_1 = computeShift(Companion_instance_0, _get_hashSize__tftcho(this));
    this.modCount_1 = 0;
    this._size_1 = 0;
    this.isReadOnly_1 = false;
  }
  protoOf(InternalHashMap).get_size_woubt6_k$ = function () {
    return this._size_1;
  };
  protoOf(InternalHashMap).containsValue_yf2ykl_k$ = function (value) {
    return findValue(this, value) >= 0;
  };
  protoOf(InternalHashMap).get_wei43m_k$ = function (key) {
    var index = findKey(this, key);
    if (index < 0)
      return null;
    return ensureNotNull(this.valuesArray_1)[index];
  };
  protoOf(InternalHashMap).contains_vbgn2f_k$ = function (key) {
    return findKey(this, key) >= 0;
  };
  protoOf(InternalHashMap).put_4fpzoq_k$ = function (key, value) {
    var index = addKey(this, key);
    var valuesArray = allocateValuesArray(this);
    if (index < 0) {
      var oldValue = valuesArray[(-index | 0) - 1 | 0];
      valuesArray[(-index | 0) - 1 | 0] = value;
      return oldValue;
    } else {
      valuesArray[index] = value;
      return null;
    }
  };
  protoOf(InternalHashMap).remove_gppy8k_k$ = function (key) {
    var index = removeKey(this, key);
    if (index < 0)
      return null;
    var valuesArray = ensureNotNull(this.valuesArray_1);
    var oldValue = valuesArray[index];
    resetAt(valuesArray, index);
    return oldValue;
  };
  protoOf(InternalHashMap).clear_j9egeb_k$ = function () {
    this.checkIsMutable_h5js84_k$();
    var inductionVariable = 0;
    var last = this.length_1 - 1 | 0;
    if (inductionVariable <= last)
      do {
        var i = inductionVariable;
        inductionVariable = inductionVariable + 1 | 0;
        var hash = this.presenceArray_1[i];
        if (hash >= 0) {
          this.hashArray_1[hash] = 0;
          this.presenceArray_1[i] = -1;
        }
      }
       while (!(i === last));
    resetRange(this.keysArray_1, 0, this.length_1);
    var tmp1_safe_receiver = this.valuesArray_1;
    if (tmp1_safe_receiver == null)
      null;
    else {
      resetRange(tmp1_safe_receiver, 0, this.length_1);
    }
    this._size_1 = 0;
    this.length_1 = 0;
    registerModification(this);
  };
  protoOf(InternalHashMap).equals = function (other) {
    var tmp;
    if (other === this) {
      tmp = true;
    } else {
      var tmp_0;
      if (!(other == null) ? isInterface(other, Map_0) : false) {
        tmp_0 = contentEquals(this, other);
      } else {
        tmp_0 = false;
      }
      tmp = tmp_0;
    }
    return tmp;
  };
  protoOf(InternalHashMap).hashCode = function () {
    var result = 0;
    var it = this.entriesIterator_or017i_k$();
    while (it.hasNext_bitz1p_k$()) {
      result = result + it.nextHashCode_esvjde_k$() | 0;
    }
    return result;
  };
  protoOf(InternalHashMap).toString = function () {
    var sb = StringBuilder_init_$Create$(2 + imul(this._size_1, 3) | 0);
    sb.append_22ad7x_k$('{');
    var i = 0;
    var it = this.entriesIterator_or017i_k$();
    while (it.hasNext_bitz1p_k$()) {
      if (i > 0) {
        sb.append_22ad7x_k$(', ');
      }
      it.nextAppendString_konuli_k$(sb);
      i = i + 1 | 0;
    }
    sb.append_22ad7x_k$('}');
    return sb.toString();
  };
  protoOf(InternalHashMap).checkIsMutable_h5js84_k$ = function () {
    if (this.isReadOnly_1)
      throw UnsupportedOperationException_init_$Create$();
  };
  protoOf(InternalHashMap).containsEntry_jg6xfi_k$ = function (entry) {
    var index = findKey(this, entry.get_key_18j28a_k$());
    if (index < 0)
      return false;
    return equals(ensureNotNull(this.valuesArray_1)[index], entry.get_value_j01efc_k$());
  };
  protoOf(InternalHashMap).containsOtherEntry_yvdc55_k$ = function (entry) {
    return this.containsEntry_jg6xfi_k$(isInterface(entry, Entry) ? entry : THROW_CCE());
  };
  protoOf(InternalHashMap).keysIterator_mjslfm_k$ = function () {
    return new KeysItr(this);
  };
  protoOf(InternalHashMap).valuesIterator_3ptos0_k$ = function () {
    return new ValuesItr(this);
  };
  protoOf(InternalHashMap).entriesIterator_or017i_k$ = function () {
    return new EntriesItr(this);
  };
  function InternalMap() {
  }
  function LinkedHashMap_init_$Init$($this) {
    HashMap_init_$Init$_0($this);
    LinkedHashMap.call($this);
    return $this;
  }
  function LinkedHashMap_init_$Create$() {
    return LinkedHashMap_init_$Init$(objectCreate(protoOf(LinkedHashMap)));
  }
  function LinkedHashMap_init_$Init$_0(initialCapacity, $this) {
    HashMap_init_$Init$_2(initialCapacity, $this);
    LinkedHashMap.call($this);
    return $this;
  }
  function LinkedHashMap_init_$Create$_0(initialCapacity) {
    return LinkedHashMap_init_$Init$_0(initialCapacity, objectCreate(protoOf(LinkedHashMap)));
  }
  protoOf(LinkedHashMap).checkIsMutable_h5js84_k$ = function () {
    return this.internalMap_1.checkIsMutable_h5js84_k$();
  };
  function LinkedHashMap() {
  }
  function LinkedHashSet_init_$Init$($this) {
    HashSet_init_$Init$_0($this);
    LinkedHashSet.call($this);
    return $this;
  }
  function LinkedHashSet_init_$Create$() {
    return LinkedHashSet_init_$Init$(objectCreate(protoOf(LinkedHashSet)));
  }
  function LinkedHashSet_init_$Init$_0(elements, $this) {
    HashSet_init_$Init$_1(elements, $this);
    LinkedHashSet.call($this);
    return $this;
  }
  function LinkedHashSet_init_$Create$_0(elements) {
    return LinkedHashSet_init_$Init$_0(elements, objectCreate(protoOf(LinkedHashSet)));
  }
  function LinkedHashSet_init_$Init$_1(initialCapacity, loadFactor, $this) {
    HashSet_init_$Init$_2(initialCapacity, loadFactor, $this);
    LinkedHashSet.call($this);
    return $this;
  }
  function LinkedHashSet_init_$Init$_2(initialCapacity, $this) {
    LinkedHashSet_init_$Init$_1(initialCapacity, 1.0, $this);
    return $this;
  }
  function LinkedHashSet_init_$Create$_1(initialCapacity) {
    return LinkedHashSet_init_$Init$_2(initialCapacity, objectCreate(protoOf(LinkedHashSet)));
  }
  protoOf(LinkedHashSet).checkIsMutable_h5js84_k$ = function () {
    return this.internalMap_1.checkIsMutable_h5js84_k$();
  };
  function LinkedHashSet() {
  }
  function RandomAccess() {
  }
  function abs(n) {
    return n < 0 ? -n | 0 | 0 : n;
  }
  function round(x) {
    if (!(x % 0.5 === 0.0)) {
      return Math.round(x);
    }
    // Inline function 'kotlin.math.floor' call
    var floor = Math.floor(x);
    var tmp;
    if (floor % 2 === 0.0) {
      tmp = floor;
    } else {
      // Inline function 'kotlin.math.ceil' call
      tmp = Math.ceil(x);
    }
    return tmp;
  }
  function get_INV_2_26() {
    _init_properties_PlatformRandom_kt__6kjv62();
    return INV_2_26;
  }
  var INV_2_26;
  function get_INV_2_53() {
    _init_properties_PlatformRandom_kt__6kjv62();
    return INV_2_53;
  }
  var INV_2_53;
  function doubleFromParts(hi26, low27) {
    _init_properties_PlatformRandom_kt__6kjv62();
    return hi26 * get_INV_2_26() + low27 * get_INV_2_53();
  }
  function defaultPlatformRandom() {
    _init_properties_PlatformRandom_kt__6kjv62();
    // Inline function 'kotlin.js.unsafeCast' call
    var tmp$ret$0 = Math.random() * Math.pow(2, 32) | 0;
    return Random_0(tmp$ret$0);
  }
  var properties_initialized_PlatformRandom_kt_uibhw8;
  function _init_properties_PlatformRandom_kt__6kjv62() {
    if (!properties_initialized_PlatformRandom_kt_uibhw8) {
      properties_initialized_PlatformRandom_kt_uibhw8 = true;
      // Inline function 'kotlin.math.pow' call
      INV_2_26 = Math.pow(2.0, -26);
      // Inline function 'kotlin.math.pow' call
      INV_2_53 = Math.pow(2.0, -53);
    }
  }
  function KProperty1() {
  }
  function StringBuilder_init_$Init$(capacity, $this) {
    StringBuilder_init_$Init$_0($this);
    return $this;
  }
  function StringBuilder_init_$Create$(capacity) {
    return StringBuilder_init_$Init$(capacity, objectCreate(protoOf(StringBuilder)));
  }
  function StringBuilder_init_$Init$_0($this) {
    StringBuilder.call($this, '');
    return $this;
  }
  function StringBuilder_init_$Create$_0() {
    return StringBuilder_init_$Init$_0(objectCreate(protoOf(StringBuilder)));
  }
  function StringBuilder(content) {
    this.string_1 = !(content === undefined) ? content : '';
  }
  protoOf(StringBuilder).get_length_g42xv3_k$ = function () {
    // Inline function 'kotlin.js.asDynamic' call
    return this.string_1.length;
  };
  protoOf(StringBuilder).get_kdzpvg_k$ = function (index) {
    // Inline function 'kotlin.text.getOrElse' call
    var this_0 = this.string_1;
    var tmp;
    if (index >= 0 ? index <= get_lastIndex_2(this_0) : false) {
      tmp = charSequenceGet(this_0, index);
    } else {
      throw IndexOutOfBoundsException_init_$Create$_0('index: ' + index + ', length: ' + this.get_length_g42xv3_k$() + '}');
    }
    return tmp;
  };
  protoOf(StringBuilder).subSequence_hm5hnj_k$ = function (startIndex, endIndex) {
    // Inline function 'kotlin.text.substring' call
    // Inline function 'kotlin.js.asDynamic' call
    return this.string_1.substring(startIndex, endIndex);
  };
  protoOf(StringBuilder).append_58al37_k$ = function (value) {
    this.string_1 = this.string_1 + toString(value);
    return this;
  };
  protoOf(StringBuilder).append_jgojdo_k$ = function (value) {
    this.string_1 = this.string_1 + toString_0(value);
    return this;
  };
  protoOf(StringBuilder).append_t8pm91_k$ = function (value) {
    this.string_1 = this.string_1 + toString_0(value);
    return this;
  };
  protoOf(StringBuilder).append_uppzia_k$ = function (value) {
    return this.append_22ad7x_k$(value.toString());
  };
  protoOf(StringBuilder).append_cu3spi_k$ = function (value) {
    return this.append_22ad7x_k$(value.toString());
  };
  protoOf(StringBuilder).append_22ad7x_k$ = function (value) {
    var tmp = this;
    var tmp_0 = this.string_1;
    tmp.string_1 = tmp_0 + (value == null ? 'null' : value);
    return this;
  };
  protoOf(StringBuilder).setLength_oy0ork_k$ = function (newLength) {
    if (newLength < 0) {
      throw IllegalArgumentException_init_$Create$_0('Negative new length: ' + newLength + '.');
    }
    if (newLength <= this.get_length_g42xv3_k$()) {
      var tmp = this;
      // Inline function 'kotlin.text.substring' call
      // Inline function 'kotlin.js.asDynamic' call
      tmp.string_1 = this.string_1.substring(0, newLength);
    } else {
      var inductionVariable = this.get_length_g42xv3_k$();
      if (inductionVariable < newLength)
        do {
          var i = inductionVariable;
          inductionVariable = inductionVariable + 1 | 0;
          this.string_1 = this.string_1 + toString(_Char___init__impl__6a9atx(0));
        }
         while (inductionVariable < newLength);
    }
  };
  protoOf(StringBuilder).toString = function () {
    return this.string_1;
  };
  function uppercaseChar(_this__u8e3s4) {
    // Inline function 'kotlin.text.uppercase' call
    // Inline function 'kotlin.js.unsafeCast' call
    // Inline function 'kotlin.js.asDynamic' call
    var uppercase = toString(_this__u8e3s4).toUpperCase();
    return uppercase.length > 1 ? _this__u8e3s4 : charSequenceGet(uppercase, 0);
  }
  function isDigit(_this__u8e3s4) {
    if (_Char___init__impl__6a9atx(48) <= _this__u8e3s4 ? _this__u8e3s4 <= _Char___init__impl__6a9atx(57) : false) {
      return true;
    }
    if (Char__compareTo_impl_ypi4mb(_this__u8e3s4, _Char___init__impl__6a9atx(128)) < 0) {
      return false;
    }
    return isDigitImpl(_this__u8e3s4);
  }
  function isWhitespace(_this__u8e3s4) {
    return isWhitespaceImpl(_this__u8e3s4);
  }
  function checkRadix(radix) {
    if (!(2 <= radix ? radix <= 36 : false)) {
      throw IllegalArgumentException_init_$Create$_0('radix ' + radix + ' was not in valid range 2..36');
    }
    return radix;
  }
  function toInt(_this__u8e3s4) {
    var tmp0_elvis_lhs = toIntOrNull(_this__u8e3s4);
    var tmp;
    if (tmp0_elvis_lhs == null) {
      numberFormatError(_this__u8e3s4);
    } else {
      tmp = tmp0_elvis_lhs;
    }
    return tmp;
  }
  function toDouble(_this__u8e3s4) {
    // Inline function 'kotlin.also' call
    // Inline function 'kotlin.js.unsafeCast' call
    // Inline function 'kotlin.js.asDynamic' call
    var this_0 = +_this__u8e3s4;
    // Inline function 'kotlin.contracts.contract' call
    // Inline function 'kotlin.text.toDouble.<anonymous>' call
    if ((isNaN_0(this_0) ? !isNaN_1(_this__u8e3s4) : false) ? true : this_0 === 0.0 ? isBlank(_this__u8e3s4) : false) {
      numberFormatError(_this__u8e3s4);
    }
    return this_0;
  }
  function toDoubleOrNull(_this__u8e3s4) {
    // Inline function 'kotlin.takeIf' call
    // Inline function 'kotlin.js.unsafeCast' call
    // Inline function 'kotlin.js.asDynamic' call
    var this_0 = +_this__u8e3s4;
    // Inline function 'kotlin.contracts.contract' call
    var tmp;
    // Inline function 'kotlin.text.toDoubleOrNull.<anonymous>' call
    if (!((isNaN_0(this_0) ? !isNaN_1(_this__u8e3s4) : false) ? true : this_0 === 0.0 ? isBlank(_this__u8e3s4) : false)) {
      tmp = this_0;
    } else {
      tmp = null;
    }
    return tmp;
  }
  function isNaN_1(_this__u8e3s4) {
    // Inline function 'kotlin.text.lowercase' call
    // Inline function 'kotlin.js.asDynamic' call
    switch (_this__u8e3s4.toLowerCase()) {
      case 'nan':
      case '+nan':
      case '-nan':
        return true;
      default:
        return false;
    }
  }
  function digitOf(char, radix) {
    // Inline function 'kotlin.let' call
    // Inline function 'kotlin.contracts.contract' call
    // Inline function 'kotlin.text.digitOf.<anonymous>' call
    var it = (Char__compareTo_impl_ypi4mb(char, _Char___init__impl__6a9atx(48)) >= 0 ? Char__compareTo_impl_ypi4mb(char, _Char___init__impl__6a9atx(57)) <= 0 : false) ? Char__minus_impl_a2frrh(char, _Char___init__impl__6a9atx(48)) : (Char__compareTo_impl_ypi4mb(char, _Char___init__impl__6a9atx(65)) >= 0 ? Char__compareTo_impl_ypi4mb(char, _Char___init__impl__6a9atx(90)) <= 0 : false) ? Char__minus_impl_a2frrh(char, _Char___init__impl__6a9atx(65)) + 10 | 0 : (Char__compareTo_impl_ypi4mb(char, _Char___init__impl__6a9atx(97)) >= 0 ? Char__compareTo_impl_ypi4mb(char, _Char___init__impl__6a9atx(122)) <= 0 : false) ? Char__minus_impl_a2frrh(char, _Char___init__impl__6a9atx(97)) + 10 | 0 : Char__compareTo_impl_ypi4mb(char, _Char___init__impl__6a9atx(128)) < 0 ? -1 : (Char__compareTo_impl_ypi4mb(char, _Char___init__impl__6a9atx(65313)) >= 0 ? Char__compareTo_impl_ypi4mb(char, _Char___init__impl__6a9atx(65338)) <= 0 : false) ? Char__minus_impl_a2frrh(char, _Char___init__impl__6a9atx(65313)) + 10 | 0 : (Char__compareTo_impl_ypi4mb(char, _Char___init__impl__6a9atx(65345)) >= 0 ? Char__compareTo_impl_ypi4mb(char, _Char___init__impl__6a9atx(65370)) <= 0 : false) ? Char__minus_impl_a2frrh(char, _Char___init__impl__6a9atx(65345)) + 10 | 0 : digitToIntImpl(char);
    return it >= radix ? -1 : it;
  }
  function Regex_init_$Init$(pattern, $this) {
    Regex.call($this, pattern, emptySet());
    return $this;
  }
  function Regex_init_$Create$(pattern) {
    return Regex_init_$Init$(pattern, objectCreate(protoOf(Regex)));
  }
  function Companion_1() {
    Companion_instance_1 = this;
    this.patternEscape_1 = new RegExp('[\\\\^$*+?.()|[\\]{}]', 'g');
    this.replacementEscape_1 = new RegExp('[\\\\$]', 'g');
    this.nativeReplacementEscape_1 = new RegExp('\\$', 'g');
  }
  protoOf(Companion_1).escape_984trb_k$ = function (literal) {
    // Inline function 'kotlin.text.nativeReplace' call
    var pattern = this.patternEscape_1;
    // Inline function 'kotlin.js.asDynamic' call
    return literal.replace(pattern, '\\$&');
  };
  var Companion_instance_1;
  function Companion_getInstance_1() {
    if (Companion_instance_1 == null)
      new Companion_1();
    return Companion_instance_1;
  }
  function Regex(pattern, options) {
    Companion_getInstance_1();
    this.pattern_1 = pattern;
    this.options_1 = toSet(options);
    this.nativePattern_1 = new RegExp(pattern, toFlags(options, 'gu'));
    this.nativeStickyPattern_1 = null;
    this.nativeMatchesEntirePattern_1 = null;
  }
  protoOf(Regex).find_jq9i5o_k$ = function (input, startIndex) {
    if (startIndex < 0 ? true : startIndex > charSequenceLength(input)) {
      throw IndexOutOfBoundsException_init_$Create$_0('Start index out of bounds: ' + startIndex + ', input length: ' + charSequenceLength(input));
    }
    return findNext(this.nativePattern_1, toString_1(input), startIndex, this.nativePattern_1);
  };
  protoOf(Regex).find$default_xakyli_k$ = function (input, startIndex, $super) {
    startIndex = startIndex === VOID ? 0 : startIndex;
    return $super === VOID ? this.find_jq9i5o_k$(input, startIndex) : $super.find_jq9i5o_k$.call(this, input, startIndex);
  };
  protoOf(Regex).toString = function () {
    return this.nativePattern_1.toString();
  };
  function MatchGroup(value) {
    this.value_1 = value;
  }
  protoOf(MatchGroup).toString = function () {
    return 'MatchGroup(value=' + this.value_1 + ')';
  };
  protoOf(MatchGroup).hashCode = function () {
    return getStringHashCode(this.value_1);
  };
  protoOf(MatchGroup).equals = function (other) {
    if (this === other)
      return true;
    if (!(other instanceof MatchGroup))
      return false;
    var tmp0_other_with_cast = other instanceof MatchGroup ? other : THROW_CCE();
    if (!(this.value_1 === tmp0_other_with_cast.value_1))
      return false;
    return true;
  };
  function toFlags(_this__u8e3s4, prepend) {
    return joinToString_0(_this__u8e3s4, '', prepend, VOID, VOID, VOID, toFlags$lambda);
  }
  function findNext(_this__u8e3s4, input, from, nextPattern) {
    _this__u8e3s4.lastIndex = from;
    var match = _this__u8e3s4.exec(input);
    if (match == null)
      return null;
    var range = numberRangeToNumber(match.index, _this__u8e3s4.lastIndex - 1 | 0);
    return new findNext$1(range, match, nextPattern, input);
  }
  function toFlags$lambda(it) {
    return it.value_1;
  }
  function findNext$o$groups$o$iterator$lambda(this$0) {
    return function (it) {
      return this$0.get_c1px32_k$(it);
    };
  }
  function findNext$1$groups$1($match, this$0) {
    this.$match_1 = $match;
    this.this$0__1 = this$0;
    AbstractCollection.call(this);
  }
  protoOf(findNext$1$groups$1).get_size_woubt6_k$ = function () {
    return this.$match_1.length;
  };
  protoOf(findNext$1$groups$1).iterator_jk1svi_k$ = function () {
    var tmp = asSequence(get_indices_0(this));
    return map(tmp, findNext$o$groups$o$iterator$lambda(this)).iterator_jk1svi_k$();
  };
  protoOf(findNext$1$groups$1).get_c1px32_k$ = function (index) {
    // Inline function 'kotlin.js.get' call
    // Inline function 'kotlin.js.asDynamic' call
    var tmp0_safe_receiver = this.$match_1[index];
    var tmp;
    if (tmp0_safe_receiver == null) {
      tmp = null;
    } else {
      // Inline function 'kotlin.let' call
      // Inline function 'kotlin.contracts.contract' call
      // Inline function 'kotlin.text.<no name provided>.get.<anonymous>' call
      tmp = new MatchGroup(tmp0_safe_receiver);
    }
    return tmp;
  };
  function findNext$1$groupValues$1($match) {
    this.$match_1 = $match;
    AbstractList.call(this);
  }
  protoOf(findNext$1$groupValues$1).get_size_woubt6_k$ = function () {
    return this.$match_1.length;
  };
  protoOf(findNext$1$groupValues$1).get_c1px32_k$ = function (index) {
    // Inline function 'kotlin.js.get' call
    // Inline function 'kotlin.js.asDynamic' call
    var tmp0_elvis_lhs = this.$match_1[index];
    return tmp0_elvis_lhs == null ? '' : tmp0_elvis_lhs;
  };
  function findNext$1($range, $match, $nextPattern, $input) {
    this.$range_1 = $range;
    this.$match_1 = $match;
    this.$nextPattern_1 = $nextPattern;
    this.$input_1 = $input;
    this.range_1 = $range;
    var tmp = this;
    tmp.groups_1 = new findNext$1$groups$1($match, this);
    this.groupValues__1 = null;
  }
  protoOf(findNext$1).get_groupValues_rkv314_k$ = function () {
    if (this.groupValues__1 == null) {
      var tmp = this;
      tmp.groupValues__1 = new findNext$1$groupValues$1(this.$match_1);
    }
    return ensureNotNull(this.groupValues__1);
  };
  function startsWith(_this__u8e3s4, prefix, ignoreCase) {
    ignoreCase = ignoreCase === VOID ? false : ignoreCase;
    if (!ignoreCase) {
      // Inline function 'kotlin.text.nativeStartsWith' call
      // Inline function 'kotlin.js.asDynamic' call
      return _this__u8e3s4.startsWith(prefix, 0);
    } else
      return regionMatches(_this__u8e3s4, 0, prefix, 0, prefix.length, ignoreCase);
  }
  function isBlank(_this__u8e3s4) {
    var tmp;
    if (charSequenceLength(_this__u8e3s4) === 0) {
      tmp = true;
    } else {
      var tmp$ret$0;
      $l$block_0: {
        // Inline function 'kotlin.collections.all' call
        var this_0 = get_indices_1(_this__u8e3s4);
        var tmp_0;
        if (isInterface(this_0, Collection)) {
          tmp_0 = this_0.isEmpty_y1axqb_k$();
        } else {
          tmp_0 = false;
        }
        if (tmp_0) {
          tmp$ret$0 = true;
          break $l$block_0;
        }
        var tmp0_iterator = this_0.iterator_jk1svi_k$();
        while (tmp0_iterator.hasNext_bitz1p_k$()) {
          var element = tmp0_iterator.next_20eer_k$();
          // Inline function 'kotlin.text.isBlank.<anonymous>' call
          if (!isWhitespace(charSequenceGet(_this__u8e3s4, element))) {
            tmp$ret$0 = false;
            break $l$block_0;
          }
        }
        tmp$ret$0 = true;
      }
      tmp = tmp$ret$0;
    }
    return tmp;
  }
  function replace(_this__u8e3s4, oldChar, newChar, ignoreCase) {
    ignoreCase = ignoreCase === VOID ? false : ignoreCase;
    // Inline function 'kotlin.text.nativeReplace' call
    var pattern = new RegExp(Companion_getInstance_1().escape_984trb_k$(toString(oldChar)), ignoreCase ? 'gui' : 'gu');
    var replacement = toString(newChar);
    // Inline function 'kotlin.js.asDynamic' call
    return _this__u8e3s4.replace(pattern, replacement);
  }
  function regionMatches(_this__u8e3s4, thisOffset, other, otherOffset, length, ignoreCase) {
    ignoreCase = ignoreCase === VOID ? false : ignoreCase;
    return regionMatchesImpl(_this__u8e3s4, thisOffset, other, otherOffset, length, ignoreCase);
  }
  function get_indices(_this__u8e3s4) {
    return new IntRange(0, get_lastIndex(_this__u8e3s4));
  }
  function average(_this__u8e3s4) {
    var sum = 0.0;
    var count = 0;
    var inductionVariable = 0;
    var last = _this__u8e3s4.length;
    while (inductionVariable < last) {
      var element = _this__u8e3s4[inductionVariable];
      inductionVariable = inductionVariable + 1 | 0;
      sum = sum + element;
      count = count + 1 | 0;
    }
    var tmp;
    if (count === 0) {
      tmp = NaN;
    } else {
      tmp = sum / count;
    }
    return tmp;
  }
  function toList(_this__u8e3s4) {
    switch (_this__u8e3s4.length) {
      case 0:
        return emptyList();
      case 1:
        return listOf(_this__u8e3s4[0]);
      default:
        return toMutableList(_this__u8e3s4);
    }
  }
  function indexOf(_this__u8e3s4, element) {
    if (element == null) {
      var inductionVariable = 0;
      var last = _this__u8e3s4.length - 1 | 0;
      if (inductionVariable <= last)
        do {
          var index = inductionVariable;
          inductionVariable = inductionVariable + 1 | 0;
          if (_this__u8e3s4[index] == null) {
            return index;
          }
        }
         while (inductionVariable <= last);
    } else {
      var inductionVariable_0 = 0;
      var last_0 = _this__u8e3s4.length - 1 | 0;
      if (inductionVariable_0 <= last_0)
        do {
          var index_0 = inductionVariable_0;
          inductionVariable_0 = inductionVariable_0 + 1 | 0;
          if (equals(element, _this__u8e3s4[index_0])) {
            return index_0;
          }
        }
         while (inductionVariable_0 <= last_0);
    }
    return -1;
  }
  function contains(_this__u8e3s4, element) {
    return indexOf(_this__u8e3s4, element) >= 0;
  }
  function contains_0(_this__u8e3s4, element) {
    return indexOf_0(_this__u8e3s4, element) >= 0;
  }
  function single(_this__u8e3s4) {
    var tmp;
    switch (_this__u8e3s4.length) {
      case 0:
        throw NoSuchElementException_init_$Create$_0('Array is empty.');
      case 1:
        tmp = _this__u8e3s4[0];
        break;
      default:
        throw IllegalArgumentException_init_$Create$_0('Array has more than one element.');
    }
    return tmp;
  }
  function get_lastIndex(_this__u8e3s4) {
    return _this__u8e3s4.length - 1 | 0;
  }
  function toMutableList(_this__u8e3s4) {
    return ArrayList_init_$Create$_1(asCollection(_this__u8e3s4));
  }
  function get_lastIndex_0(_this__u8e3s4) {
    return _this__u8e3s4.length - 1 | 0;
  }
  function indexOf_0(_this__u8e3s4, element) {
    var inductionVariable = 0;
    var last = _this__u8e3s4.length - 1 | 0;
    if (inductionVariable <= last)
      do {
        var index = inductionVariable;
        inductionVariable = inductionVariable + 1 | 0;
        if (element === _this__u8e3s4[index]) {
          return index;
        }
      }
       while (inductionVariable <= last);
    return -1;
  }
  function joinToString(_this__u8e3s4, separator, prefix, postfix, limit, truncated, transform) {
    separator = separator === VOID ? ', ' : separator;
    prefix = prefix === VOID ? '' : prefix;
    postfix = postfix === VOID ? '' : postfix;
    limit = limit === VOID ? -1 : limit;
    truncated = truncated === VOID ? '...' : truncated;
    transform = transform === VOID ? null : transform;
    return joinTo(_this__u8e3s4, StringBuilder_init_$Create$_0(), separator, prefix, postfix, limit, truncated, transform).toString();
  }
  function toCollection(_this__u8e3s4, destination) {
    var inductionVariable = 0;
    var last = _this__u8e3s4.length;
    while (inductionVariable < last) {
      var item = _this__u8e3s4[inductionVariable];
      inductionVariable = inductionVariable + 1 | 0;
      destination.add_utx5q5_k$(item);
    }
    return destination;
  }
  function joinTo(_this__u8e3s4, buffer, separator, prefix, postfix, limit, truncated, transform) {
    separator = separator === VOID ? ', ' : separator;
    prefix = prefix === VOID ? '' : prefix;
    postfix = postfix === VOID ? '' : postfix;
    limit = limit === VOID ? -1 : limit;
    truncated = truncated === VOID ? '...' : truncated;
    transform = transform === VOID ? null : transform;
    buffer.append_jgojdo_k$(prefix);
    var count = 0;
    var inductionVariable = 0;
    var last = _this__u8e3s4.length;
    $l$loop: while (inductionVariable < last) {
      var element = _this__u8e3s4[inductionVariable];
      inductionVariable = inductionVariable + 1 | 0;
      count = count + 1 | 0;
      if (count > 1) {
        buffer.append_jgojdo_k$(separator);
      }
      if (limit < 0 ? true : count <= limit) {
        appendElement(buffer, element, transform);
      } else
        break $l$loop;
    }
    if (limit >= 0 ? count > limit : false) {
      buffer.append_jgojdo_k$(truncated);
    }
    buffer.append_jgojdo_k$(postfix);
    return buffer;
  }
  function joinToString_0(_this__u8e3s4, separator, prefix, postfix, limit, truncated, transform) {
    separator = separator === VOID ? ', ' : separator;
    prefix = prefix === VOID ? '' : prefix;
    postfix = postfix === VOID ? '' : postfix;
    limit = limit === VOID ? -1 : limit;
    truncated = truncated === VOID ? '...' : truncated;
    transform = transform === VOID ? null : transform;
    return joinTo_0(_this__u8e3s4, StringBuilder_init_$Create$_0(), separator, prefix, postfix, limit, truncated, transform).toString();
  }
  function joinTo_0(_this__u8e3s4, buffer, separator, prefix, postfix, limit, truncated, transform) {
    separator = separator === VOID ? ', ' : separator;
    prefix = prefix === VOID ? '' : prefix;
    postfix = postfix === VOID ? '' : postfix;
    limit = limit === VOID ? -1 : limit;
    truncated = truncated === VOID ? '...' : truncated;
    transform = transform === VOID ? null : transform;
    buffer.append_jgojdo_k$(prefix);
    var count = 0;
    var tmp0_iterator = _this__u8e3s4.iterator_jk1svi_k$();
    $l$loop: while (tmp0_iterator.hasNext_bitz1p_k$()) {
      var element = tmp0_iterator.next_20eer_k$();
      count = count + 1 | 0;
      if (count > 1) {
        buffer.append_jgojdo_k$(separator);
      }
      if (limit < 0 ? true : count <= limit) {
        appendElement(buffer, element, transform);
      } else
        break $l$loop;
    }
    if (limit >= 0 ? count > limit : false) {
      buffer.append_jgojdo_k$(truncated);
    }
    buffer.append_jgojdo_k$(postfix);
    return buffer;
  }
  function lastOrNull(_this__u8e3s4) {
    if (isInterface(_this__u8e3s4, List))
      return _this__u8e3s4.isEmpty_y1axqb_k$() ? null : _this__u8e3s4.get_c1px32_k$(_this__u8e3s4.get_size_woubt6_k$() - 1 | 0);
    else {
      var iterator = _this__u8e3s4.iterator_jk1svi_k$();
      if (!iterator.hasNext_bitz1p_k$())
        return null;
      var last = iterator.next_20eer_k$();
      while (iterator.hasNext_bitz1p_k$())
        last = iterator.next_20eer_k$();
      return last;
    }
  }
  function firstOrNull(_this__u8e3s4) {
    return _this__u8e3s4.isEmpty_y1axqb_k$() ? null : _this__u8e3s4.get_c1px32_k$(0);
  }
  function plus(_this__u8e3s4, elements) {
    if (isInterface(elements, Collection)) {
      var result = ArrayList_init_$Create$_0(_this__u8e3s4.get_size_woubt6_k$() + elements.get_size_woubt6_k$() | 0);
      result.addAll_h3ej1q_k$(_this__u8e3s4);
      result.addAll_h3ej1q_k$(elements);
      return result;
    } else {
      var result_0 = ArrayList_init_$Create$_1(_this__u8e3s4);
      addAll(result_0, elements);
      return result_0;
    }
  }
  function toList_0(_this__u8e3s4) {
    if (isInterface(_this__u8e3s4, Collection)) {
      var tmp;
      switch (_this__u8e3s4.get_size_woubt6_k$()) {
        case 0:
          tmp = emptyList();
          break;
        case 1:
          var tmp_0;
          if (isInterface(_this__u8e3s4, List)) {
            tmp_0 = _this__u8e3s4.get_c1px32_k$(0);
          } else {
            tmp_0 = _this__u8e3s4.iterator_jk1svi_k$().next_20eer_k$();
          }

          tmp = listOf(tmp_0);
          break;
        default:
          tmp = toMutableList_0(_this__u8e3s4);
          break;
      }
      return tmp;
    }
    return optimizeReadOnlyList(toMutableList_1(_this__u8e3s4));
  }
  function max(_this__u8e3s4) {
    var iterator = _this__u8e3s4.iterator_jk1svi_k$();
    if (!iterator.hasNext_bitz1p_k$())
      throw NoSuchElementException_init_$Create$();
    var max = iterator.next_20eer_k$();
    while (iterator.hasNext_bitz1p_k$()) {
      var e = iterator.next_20eer_k$();
      if (compareTo(max, e) < 0)
        max = e;
    }
    return max;
  }
  function last(_this__u8e3s4) {
    if (_this__u8e3s4.isEmpty_y1axqb_k$())
      throw NoSuchElementException_init_$Create$_0('List is empty.');
    return _this__u8e3s4.get_c1px32_k$(get_lastIndex_1(_this__u8e3s4));
  }
  function getOrNull(_this__u8e3s4, index) {
    return (index >= 0 ? index <= get_lastIndex_1(_this__u8e3s4) : false) ? _this__u8e3s4.get_c1px32_k$(index) : null;
  }
  function distinct(_this__u8e3s4) {
    return toList_0(toMutableSet(_this__u8e3s4));
  }
  function drop(_this__u8e3s4, n) {
    // Inline function 'kotlin.require' call
    // Inline function 'kotlin.contracts.contract' call
    if (!(n >= 0)) {
      // Inline function 'kotlin.collections.drop.<anonymous>' call
      var message = 'Requested element count ' + n + ' is less than zero.';
      throw IllegalArgumentException_init_$Create$_0(toString_1(message));
    }
    if (n === 0)
      return toList_0(_this__u8e3s4);
    var list;
    if (isInterface(_this__u8e3s4, Collection)) {
      var resultSize = _this__u8e3s4.get_size_woubt6_k$() - n | 0;
      if (resultSize <= 0)
        return emptyList();
      if (resultSize === 1)
        return listOf(last_0(_this__u8e3s4));
      list = ArrayList_init_$Create$_0(resultSize);
      if (isInterface(_this__u8e3s4, List)) {
        if (isInterface(_this__u8e3s4, RandomAccess)) {
          var inductionVariable = n;
          var last = _this__u8e3s4.get_size_woubt6_k$();
          if (inductionVariable < last)
            do {
              var index = inductionVariable;
              inductionVariable = inductionVariable + 1 | 0;
              list.add_utx5q5_k$(_this__u8e3s4.get_c1px32_k$(index));
            }
             while (inductionVariable < last);
        } else {
          // Inline function 'kotlin.collections.iterator' call
          var tmp1_iterator = _this__u8e3s4.listIterator_70e65o_k$(n);
          while (tmp1_iterator.hasNext_bitz1p_k$()) {
            var item = tmp1_iterator.next_20eer_k$();
            list.add_utx5q5_k$(item);
          }
        }
        return list;
      }
    } else {
      list = ArrayList_init_$Create$();
    }
    var count = 0;
    var tmp2_iterator = _this__u8e3s4.iterator_jk1svi_k$();
    while (tmp2_iterator.hasNext_bitz1p_k$()) {
      var item_0 = tmp2_iterator.next_20eer_k$();
      if (count >= n) {
        list.add_utx5q5_k$(item_0);
      } else {
        count = count + 1 | 0;
      }
    }
    return optimizeReadOnlyList(list);
  }
  function first(_this__u8e3s4) {
    if (_this__u8e3s4.isEmpty_y1axqb_k$())
      throw NoSuchElementException_init_$Create$_0('List is empty.');
    return _this__u8e3s4.get_c1px32_k$(0);
  }
  function toFloatArray(_this__u8e3s4) {
    var result = new Float32Array(_this__u8e3s4.get_size_woubt6_k$());
    var index = 0;
    var tmp0_iterator = _this__u8e3s4.iterator_jk1svi_k$();
    while (tmp0_iterator.hasNext_bitz1p_k$()) {
      var element = tmp0_iterator.next_20eer_k$();
      var tmp1 = index;
      index = tmp1 + 1 | 0;
      result[tmp1] = element;
    }
    return result;
  }
  function first_0(_this__u8e3s4) {
    if (isInterface(_this__u8e3s4, List))
      return first(_this__u8e3s4);
    else {
      var iterator = _this__u8e3s4.iterator_jk1svi_k$();
      if (!iterator.hasNext_bitz1p_k$())
        throw NoSuchElementException_init_$Create$_0('Collection is empty.');
      return iterator.next_20eer_k$();
    }
  }
  function average_0(_this__u8e3s4) {
    var sum = 0.0;
    var count = 0;
    var tmp0_iterator = _this__u8e3s4.iterator_jk1svi_k$();
    while (tmp0_iterator.hasNext_bitz1p_k$()) {
      var element = tmp0_iterator.next_20eer_k$();
      sum = sum + element;
      count = count + 1 | 0;
      checkCountOverflow(count);
    }
    var tmp;
    if (count === 0) {
      tmp = NaN;
    } else {
      tmp = sum / count;
    }
    return tmp;
  }
  function toSet(_this__u8e3s4) {
    if (isInterface(_this__u8e3s4, Collection)) {
      var tmp;
      switch (_this__u8e3s4.get_size_woubt6_k$()) {
        case 0:
          tmp = emptySet();
          break;
        case 1:
          var tmp_0;
          if (isInterface(_this__u8e3s4, List)) {
            tmp_0 = _this__u8e3s4.get_c1px32_k$(0);
          } else {
            tmp_0 = _this__u8e3s4.iterator_jk1svi_k$().next_20eer_k$();
          }

          tmp = setOf(tmp_0);
          break;
        default:
          tmp = toCollection_0(_this__u8e3s4, LinkedHashSet_init_$Create$_1(mapCapacity(_this__u8e3s4.get_size_woubt6_k$())));
          break;
      }
      return tmp;
    }
    return optimizeReadOnlySet(toCollection_0(_this__u8e3s4, LinkedHashSet_init_$Create$()));
  }
  function sorted(_this__u8e3s4) {
    if (isInterface(_this__u8e3s4, Collection)) {
      if (_this__u8e3s4.get_size_woubt6_k$() <= 1)
        return toList_0(_this__u8e3s4);
      // Inline function 'kotlin.apply' call
      // Inline function 'kotlin.collections.toTypedArray' call
      var tmp = copyToArray(_this__u8e3s4);
      var this_0 = isArray(tmp) ? tmp : THROW_CCE();
      // Inline function 'kotlin.contracts.contract' call
      // Inline function 'kotlin.collections.sorted.<anonymous>' call
      sort_0(this_0);
      return asList(this_0);
    }
    // Inline function 'kotlin.apply' call
    var this_1 = toMutableList_1(_this__u8e3s4);
    // Inline function 'kotlin.contracts.contract' call
    // Inline function 'kotlin.collections.sorted.<anonymous>' call
    sort(this_1);
    return this_1;
  }
  function toMutableList_0(_this__u8e3s4) {
    return ArrayList_init_$Create$_1(_this__u8e3s4);
  }
  function toMutableList_1(_this__u8e3s4) {
    if (isInterface(_this__u8e3s4, Collection))
      return toMutableList_0(_this__u8e3s4);
    return toCollection_0(_this__u8e3s4, ArrayList_init_$Create$());
  }
  function toMutableSet(_this__u8e3s4) {
    var tmp;
    if (isInterface(_this__u8e3s4, Collection)) {
      tmp = LinkedHashSet_init_$Create$_0(_this__u8e3s4);
    } else {
      tmp = toCollection_0(_this__u8e3s4, LinkedHashSet_init_$Create$());
    }
    return tmp;
  }
  function last_0(_this__u8e3s4) {
    if (isInterface(_this__u8e3s4, List))
      return last(_this__u8e3s4);
    else {
      var iterator = _this__u8e3s4.iterator_jk1svi_k$();
      if (!iterator.hasNext_bitz1p_k$())
        throw NoSuchElementException_init_$Create$_0('Collection is empty.');
      var last_0 = iterator.next_20eer_k$();
      while (iterator.hasNext_bitz1p_k$())
        last_0 = iterator.next_20eer_k$();
      return last_0;
    }
  }
  function sortedWith(_this__u8e3s4, comparator) {
    if (isInterface(_this__u8e3s4, Collection)) {
      if (_this__u8e3s4.get_size_woubt6_k$() <= 1)
        return toList_0(_this__u8e3s4);
      // Inline function 'kotlin.apply' call
      // Inline function 'kotlin.collections.toTypedArray' call
      var tmp = copyToArray(_this__u8e3s4);
      var this_0 = isArray(tmp) ? tmp : THROW_CCE();
      // Inline function 'kotlin.contracts.contract' call
      // Inline function 'kotlin.collections.sortedWith.<anonymous>' call
      sortWith_0(this_0, comparator);
      return asList(this_0);
    }
    // Inline function 'kotlin.apply' call
    var this_1 = toMutableList_1(_this__u8e3s4);
    // Inline function 'kotlin.contracts.contract' call
    // Inline function 'kotlin.collections.sortedWith.<anonymous>' call
    sortWith(this_1, comparator);
    return this_1;
  }
  function toCollection_0(_this__u8e3s4, destination) {
    var tmp0_iterator = _this__u8e3s4.iterator_jk1svi_k$();
    while (tmp0_iterator.hasNext_bitz1p_k$()) {
      var item = tmp0_iterator.next_20eer_k$();
      destination.add_utx5q5_k$(item);
    }
    return destination;
  }
  function asSequence(_this__u8e3s4) {
    // Inline function 'kotlin.sequences.Sequence' call
    return new _no_name_provided__qut3iv(_this__u8e3s4);
  }
  function _no_name_provided__qut3iv($this_asSequence) {
    this.$this_asSequence_1 = $this_asSequence;
  }
  protoOf(_no_name_provided__qut3iv).iterator_jk1svi_k$ = function () {
    // Inline function 'kotlin.collections.asSequence.<anonymous>' call
    return this.$this_asSequence_1.iterator_jk1svi_k$();
  };
  function until(_this__u8e3s4, to) {
    if (to <= IntCompanionObject_instance.MIN_VALUE)
      return Companion_getInstance_10().EMPTY_1;
    return numberRangeToNumber(_this__u8e3s4, to - 1 | 0);
  }
  function coerceIn(_this__u8e3s4, minimumValue, maximumValue) {
    if (minimumValue > maximumValue)
      throw IllegalArgumentException_init_$Create$_0('Cannot coerce value to an empty range: maximum ' + maximumValue + ' is less than minimum ' + minimumValue + '.');
    if (_this__u8e3s4 < minimumValue)
      return minimumValue;
    if (_this__u8e3s4 > maximumValue)
      return maximumValue;
    return _this__u8e3s4;
  }
  function step(_this__u8e3s4, step) {
    checkStepIsPositive(step > 0, step);
    return Companion_instance_11.fromClosedRange_y6bqsv_k$(_this__u8e3s4.first_1, _this__u8e3s4.last_1, _this__u8e3s4.step_1 > 0 ? step : -step | 0);
  }
  function downTo(_this__u8e3s4, to) {
    return Companion_instance_11.fromClosedRange_y6bqsv_k$(_this__u8e3s4, to, -1);
  }
  function coerceIn_0(_this__u8e3s4, minimumValue, maximumValue) {
    if (minimumValue > maximumValue)
      throw IllegalArgumentException_init_$Create$_0('Cannot coerce value to an empty range: maximum ' + maximumValue + ' is less than minimum ' + minimumValue + '.');
    if (_this__u8e3s4 < minimumValue)
      return minimumValue;
    if (_this__u8e3s4 > maximumValue)
      return maximumValue;
    return _this__u8e3s4;
  }
  function coerceAtLeast(_this__u8e3s4, minimumValue) {
    return _this__u8e3s4 < minimumValue ? minimumValue : _this__u8e3s4;
  }
  function coerceAtMost(_this__u8e3s4, maximumValue) {
    return _this__u8e3s4 > maximumValue ? maximumValue : _this__u8e3s4;
  }
  function toList_1(_this__u8e3s4) {
    var it = _this__u8e3s4.iterator_jk1svi_k$();
    if (!it.hasNext_bitz1p_k$())
      return emptyList();
    var element = it.next_20eer_k$();
    if (!it.hasNext_bitz1p_k$())
      return listOf(element);
    var dst = ArrayList_init_$Create$();
    dst.add_utx5q5_k$(element);
    while (it.hasNext_bitz1p_k$()) {
      dst.add_utx5q5_k$(it.next_20eer_k$());
    }
    return dst;
  }
  function map(_this__u8e3s4, transform) {
    return new TransformingSequence(_this__u8e3s4, transform);
  }
  function takeWhile(_this__u8e3s4, predicate) {
    return new TakeWhileSequence(_this__u8e3s4, predicate);
  }
  function asIterable(_this__u8e3s4) {
    // Inline function 'kotlin.collections.Iterable' call
    return new _no_name_provided__qut3iv_0(_this__u8e3s4);
  }
  function _no_name_provided__qut3iv_0($this_asIterable) {
    this.$this_asIterable_1 = $this_asIterable;
  }
  protoOf(_no_name_provided__qut3iv_0).iterator_jk1svi_k$ = function () {
    // Inline function 'kotlin.sequences.asIterable.<anonymous>' call
    return this.$this_asIterable_1.iterator_jk1svi_k$();
  };
  function drop_0(_this__u8e3s4, n) {
    // Inline function 'kotlin.require' call
    // Inline function 'kotlin.contracts.contract' call
    if (!(n >= 0)) {
      // Inline function 'kotlin.text.drop.<anonymous>' call
      var message = 'Requested character count ' + n + ' is less than zero.';
      throw IllegalArgumentException_init_$Create$_0(toString_1(message));
    }
    // Inline function 'kotlin.text.substring' call
    var startIndex = coerceAtMost(n, _this__u8e3s4.length);
    // Inline function 'kotlin.js.asDynamic' call
    return _this__u8e3s4.substring(startIndex);
  }
  function get_PI() {
    return PI;
  }
  var PI;
  function _Char___init__impl__6a9atx(value) {
    return value;
  }
  function _get_value__a43j40($this) {
    return $this;
  }
  function _Char___init__impl__6a9atx_0(code) {
    // Inline function 'kotlin.UShort.toInt' call
    var tmp$ret$0 = _UShort___get_data__impl__g0245(code) & 65535;
    return _Char___init__impl__6a9atx(tmp$ret$0);
  }
  function Char__compareTo_impl_ypi4mb($this, other) {
    return _get_value__a43j40($this) - _get_value__a43j40(other) | 0;
  }
  function Char__minus_impl_a2frrh($this, other) {
    return _get_value__a43j40($this) - _get_value__a43j40(other) | 0;
  }
  function Char__toInt_impl_vasixd($this) {
    return _get_value__a43j40($this);
  }
  function toString($this) {
    // Inline function 'kotlin.js.unsafeCast' call
    return String.fromCharCode(_get_value__a43j40($this));
  }
  function Companion_2() {
    Companion_instance_2 = this;
    this.MIN_VALUE_1 = _Char___init__impl__6a9atx(0);
    this.MAX_VALUE_1 = _Char___init__impl__6a9atx(65535);
    this.MIN_HIGH_SURROGATE_1 = _Char___init__impl__6a9atx(55296);
    this.MAX_HIGH_SURROGATE_1 = _Char___init__impl__6a9atx(56319);
    this.MIN_LOW_SURROGATE_1 = _Char___init__impl__6a9atx(56320);
    this.MAX_LOW_SURROGATE_1 = _Char___init__impl__6a9atx(57343);
    this.MIN_SURROGATE_1 = _Char___init__impl__6a9atx(55296);
    this.MAX_SURROGATE_1 = _Char___init__impl__6a9atx(57343);
    this.SIZE_BYTES_1 = 2;
    this.SIZE_BITS_1 = 16;
  }
  var Companion_instance_2;
  function Companion_getInstance_2() {
    if (Companion_instance_2 == null)
      new Companion_2();
    return Companion_instance_2;
  }
  function Char() {
  }
  function List() {
  }
  function Collection() {
  }
  function Entry() {
  }
  function Map_0() {
  }
  function Set() {
  }
  function MutableIterable() {
  }
  function Companion_3() {
  }
  var Companion_instance_3;
  function Companion_getInstance_3() {
    return Companion_instance_3;
  }
  function Enum(name, ordinal) {
    this.name_1 = name;
    this.ordinal_1 = ordinal;
  }
  protoOf(Enum).compareTo_30rs7w_k$ = function (other) {
    return compareTo(this.ordinal_1, other.ordinal_1);
  };
  protoOf(Enum).compareTo_hpufkf_k$ = function (other) {
    return this.compareTo_30rs7w_k$(other instanceof Enum ? other : THROW_CCE());
  };
  protoOf(Enum).equals = function (other) {
    return this === other;
  };
  protoOf(Enum).hashCode = function () {
    return identityHashCode(this);
  };
  protoOf(Enum).toString = function () {
    return this.name_1;
  };
  function toString_0(_this__u8e3s4) {
    var tmp1_elvis_lhs = _this__u8e3s4 == null ? null : toString_1(_this__u8e3s4);
    return tmp1_elvis_lhs == null ? 'null' : tmp1_elvis_lhs;
  }
  function implement(interfaces) {
    var maxSize = 1;
    var masks = [];
    var inductionVariable = 0;
    var last = interfaces.length;
    while (inductionVariable < last) {
      var i = interfaces[inductionVariable];
      inductionVariable = inductionVariable + 1 | 0;
      var currentSize = maxSize;
      var tmp1_elvis_lhs = i.prototype.$imask$;
      var imask = tmp1_elvis_lhs == null ? i.$imask$ : tmp1_elvis_lhs;
      if (!(imask == null)) {
        masks.push(imask);
        currentSize = imask.length;
      }
      var iid = i.$metadata$.iid;
      var tmp;
      if (iid == null) {
        tmp = null;
      } else {
        // Inline function 'kotlin.let' call
        // Inline function 'kotlin.contracts.contract' call
        // Inline function 'kotlin.js.implement.<anonymous>' call
        tmp = bitMaskWith(iid);
      }
      var iidImask = tmp;
      if (!(iidImask == null)) {
        masks.push(iidImask);
        currentSize = Math.max(currentSize, iidImask.length);
      }
      if (currentSize > maxSize) {
        maxSize = currentSize;
      }
    }
    return compositeBitMask(maxSize, masks);
  }
  function bitMaskWith(activeBit) {
    var numberIndex = activeBit >> 5;
    var intArray = new Int32Array(numberIndex + 1 | 0);
    var positionInNumber = activeBit & 31;
    var numberWithSettledBit = 1 << positionInNumber;
    intArray[numberIndex] = intArray[numberIndex] | numberWithSettledBit;
    return intArray;
  }
  function compositeBitMask(capacity, masks) {
    var tmp = 0;
    var tmp_0 = new Int32Array(capacity);
    while (tmp < capacity) {
      var tmp_1 = tmp;
      var result = 0;
      var inductionVariable = 0;
      var last = masks.length;
      while (inductionVariable < last) {
        var mask = masks[inductionVariable];
        inductionVariable = inductionVariable + 1 | 0;
        if (tmp_1 < mask.length) {
          result = result | mask[tmp_1];
        }
      }
      tmp_0[tmp_1] = result;
      tmp = tmp + 1 | 0;
    }
    return tmp_0;
  }
  function isBitSet(_this__u8e3s4, possibleActiveBit) {
    var numberIndex = possibleActiveBit >> 5;
    if (numberIndex > _this__u8e3s4.length)
      return false;
    var positionInNumber = possibleActiveBit & 31;
    var numberWithSettledBit = 1 << positionInNumber;
    return !((_this__u8e3s4[numberIndex] & numberWithSettledBit) === 0);
  }
  function fillArrayVal(array, initValue) {
    var inductionVariable = 0;
    var last = array.length - 1 | 0;
    if (inductionVariable <= last)
      do {
        var i = inductionVariable;
        inductionVariable = inductionVariable + 1 | 0;
        array[i] = initValue;
      }
       while (!(i === last));
    return array;
  }
  function arrayIterator(array) {
    return new arrayIterator$1(array);
  }
  function booleanArray(size) {
    // Inline function 'kotlin.js.unsafeCast' call
    // Inline function 'withType' call
    var type = 'BooleanArray';
    var array = fillArrayVal(Array(size), false);
    array.$type$ = type;
    return array;
  }
  function longArray(size) {
    // Inline function 'kotlin.js.unsafeCast' call
    // Inline function 'withType' call
    var type = 'LongArray';
    var array = fillArrayVal(Array(size), new Long(0, 0));
    array.$type$ = type;
    return array;
  }
  function charArrayOf(arr) {
    // Inline function 'kotlin.js.unsafeCast' call
    // Inline function 'withType' call
    var type = 'CharArray';
    var array = new Uint16Array(arr);
    array.$type$ = type;
    return array;
  }
  function longArrayOf(arr) {
    // Inline function 'kotlin.js.unsafeCast' call
    // Inline function 'withType' call
    var type = 'LongArray';
    // Inline function 'kotlin.js.asDynamic' call
    var array = arr.slice();
    array.$type$ = type;
    return array;
  }
  function arrayIterator$1($array) {
    this.$array_1 = $array;
    this.index_1 = 0;
  }
  protoOf(arrayIterator$1).hasNext_bitz1p_k$ = function () {
    return !(this.index_1 === this.$array_1.length);
  };
  protoOf(arrayIterator$1).next_20eer_k$ = function () {
    var tmp;
    if (!(this.index_1 === this.$array_1.length)) {
      var tmp1 = this.index_1;
      this.index_1 = tmp1 + 1 | 0;
      tmp = this.$array_1[tmp1];
    } else {
      throw NoSuchElementException_init_$Create$_0('' + this.index_1);
    }
    return tmp;
  };
  function get_buf() {
    _init_properties_bitUtils_kt__nfcg4k();
    return buf;
  }
  var buf;
  function get_bufFloat64() {
    _init_properties_bitUtils_kt__nfcg4k();
    return bufFloat64;
  }
  var bufFloat64;
  var bufFloat32;
  function get_bufInt32() {
    _init_properties_bitUtils_kt__nfcg4k();
    return bufInt32;
  }
  var bufInt32;
  function get_lowIndex() {
    _init_properties_bitUtils_kt__nfcg4k();
    return lowIndex;
  }
  var lowIndex;
  function get_highIndex() {
    _init_properties_bitUtils_kt__nfcg4k();
    return highIndex;
  }
  var highIndex;
  function getNumberHashCode(obj) {
    _init_properties_bitUtils_kt__nfcg4k();
    // Inline function 'kotlin.js.unsafeCast' call
    // Inline function 'kotlin.js.jsBitwiseOr' call
    // Inline function 'kotlin.js.asDynamic' call
    if ((obj | 0) === obj) {
      return numberToInt(obj);
    }
    get_bufFloat64()[0] = obj;
    return imul(get_bufInt32()[get_highIndex()], 31) + get_bufInt32()[get_lowIndex()] | 0;
  }
  var properties_initialized_bitUtils_kt_i2bo3e;
  function _init_properties_bitUtils_kt__nfcg4k() {
    if (!properties_initialized_bitUtils_kt_i2bo3e) {
      properties_initialized_bitUtils_kt_i2bo3e = true;
      buf = new ArrayBuffer(8);
      // Inline function 'kotlin.js.unsafeCast' call
      // Inline function 'kotlin.js.asDynamic' call
      bufFloat64 = new Float64Array(get_buf());
      // Inline function 'kotlin.js.unsafeCast' call
      // Inline function 'kotlin.js.asDynamic' call
      bufFloat32 = new Float32Array(get_buf());
      // Inline function 'kotlin.js.unsafeCast' call
      // Inline function 'kotlin.js.asDynamic' call
      bufInt32 = new Int32Array(get_buf());
      // Inline function 'kotlin.run' call
      // Inline function 'kotlin.contracts.contract' call
      // Inline function 'kotlin.js.lowIndex.<anonymous>' call
      get_bufFloat64()[0] = -1.0;
      lowIndex = !(get_bufInt32()[0] === 0) ? 1 : 0;
      highIndex = 1 - get_lowIndex() | 0;
    }
  }
  function charSequenceGet(a, index) {
    var tmp;
    if (isString(a)) {
      // Inline function 'kotlin.Char' call
      // Inline function 'kotlin.js.unsafeCast' call
      // Inline function 'kotlin.js.asDynamic' call
      var code = a.charCodeAt(index);
      var tmp_0;
      // Inline function 'kotlin.code' call
      Companion_getInstance_2();
      var this_0 = _Char___init__impl__6a9atx(0);
      if (code < Char__toInt_impl_vasixd(this_0)) {
        tmp_0 = true;
      } else {
        // Inline function 'kotlin.code' call
        Companion_getInstance_2();
        var this_1 = _Char___init__impl__6a9atx(65535);
        tmp_0 = code > Char__toInt_impl_vasixd(this_1);
      }
      if (tmp_0) {
        throw IllegalArgumentException_init_$Create$_0('Invalid Char code: ' + code);
      }
      tmp = numberToChar(code);
    } else {
      tmp = a.get_kdzpvg_k$(index);
    }
    return tmp;
  }
  function isString(a) {
    return typeof a === 'string';
  }
  function charSequenceLength(a) {
    var tmp;
    if (isString(a)) {
      // Inline function 'kotlin.js.unsafeCast' call
      // Inline function 'kotlin.js.asDynamic' call
      tmp = a.length;
    } else {
      tmp = a.get_length_g42xv3_k$();
    }
    return tmp;
  }
  function charSequenceSubSequence(a, startIndex, endIndex) {
    var tmp;
    if (isString(a)) {
      // Inline function 'kotlin.js.unsafeCast' call
      // Inline function 'kotlin.js.asDynamic' call
      tmp = a.substring(startIndex, endIndex);
    } else {
      tmp = a.subSequence_hm5hnj_k$(startIndex, endIndex);
    }
    return tmp;
  }
  function arrayToString(array) {
    return joinToString(array, ', ', '[', ']', VOID, VOID, arrayToString$lambda);
  }
  function arrayToString$lambda(it) {
    return toString_1(it);
  }
  function compareTo(a, b) {
    var tmp;
    switch (typeof a) {
      case 'number':
        var tmp_0;
        if (typeof b === 'number') {
          tmp_0 = doubleCompareTo(a, b);
        } else {
          if (b instanceof Long) {
            tmp_0 = doubleCompareTo(a, b.toDouble_ygsx0s_k$());
          } else {
            tmp_0 = primitiveCompareTo(a, b);
          }
        }

        tmp = tmp_0;
        break;
      case 'string':
      case 'boolean':
        tmp = primitiveCompareTo(a, b);
        break;
      default:
        tmp = compareToDoNotIntrinsicify(a, b);
        break;
    }
    return tmp;
  }
  function doubleCompareTo(a, b) {
    var tmp;
    if (a < b) {
      tmp = -1;
    } else if (a > b) {
      tmp = 1;
    } else if (a === b) {
      var tmp_0;
      if (a !== 0) {
        tmp_0 = 0;
      } else {
        // Inline function 'kotlin.js.asDynamic' call
        var ia = 1 / a;
        var tmp_1;
        // Inline function 'kotlin.js.asDynamic' call
        if (ia === 1 / b) {
          tmp_1 = 0;
        } else {
          if (ia < 0) {
            tmp_1 = -1;
          } else {
            tmp_1 = 1;
          }
        }
        tmp_0 = tmp_1;
      }
      tmp = tmp_0;
    } else if (a !== a) {
      tmp = b !== b ? 0 : 1;
    } else {
      tmp = -1;
    }
    return tmp;
  }
  function primitiveCompareTo(a, b) {
    return a < b ? -1 : a > b ? 1 : 0;
  }
  function compareToDoNotIntrinsicify(a, b) {
    return a.compareTo_hpufkf_k$(b);
  }
  function identityHashCode(obj) {
    return getObjectHashCode(obj);
  }
  function getObjectHashCode(obj) {
    // Inline function 'kotlin.js.jsIn' call
    if (!('kotlinHashCodeValue$' in obj)) {
      var hash = calculateRandomHash();
      var descriptor = new Object();
      descriptor.value = hash;
      descriptor.enumerable = false;
      Object.defineProperty(obj, 'kotlinHashCodeValue$', descriptor);
    }
    // Inline function 'kotlin.js.unsafeCast' call
    return obj['kotlinHashCodeValue$'];
  }
  function calculateRandomHash() {
    // Inline function 'kotlin.js.jsBitwiseOr' call
    return Math.random() * 4.294967296E9 | 0;
  }
  function toString_1(o) {
    var tmp;
    if (o == null) {
      tmp = 'null';
    } else if (isArrayish(o)) {
      tmp = '[...]';
    } else if (!(typeof o.toString === 'function')) {
      tmp = anyToString(o);
    } else {
      // Inline function 'kotlin.js.unsafeCast' call
      tmp = o.toString();
    }
    return tmp;
  }
  function anyToString(o) {
    return Object.prototype.toString.call(o);
  }
  function hashCode(obj) {
    if (obj == null)
      return 0;
    var typeOf = typeof obj;
    var tmp;
    switch (typeOf) {
      case 'object':
        tmp = 'function' === typeof obj.hashCode ? obj.hashCode() : getObjectHashCode(obj);
        break;
      case 'function':
        tmp = getObjectHashCode(obj);
        break;
      case 'number':
        tmp = getNumberHashCode(obj);
        break;
      case 'boolean':
        // Inline function 'kotlin.js.unsafeCast' call

        tmp = getBooleanHashCode(obj);
        break;
      case 'string':
        tmp = getStringHashCode(String(obj));
        break;
      case 'bigint':
        tmp = getBigIntHashCode(obj);
        break;
      case 'symbol':
        tmp = getSymbolHashCode(obj);
        break;
      default:
        tmp = function () {
          throw new Error('Unexpected typeof `' + typeOf + '`');
        }();
        break;
    }
    return tmp;
  }
  function getBooleanHashCode(value) {
    return value ? 1231 : 1237;
  }
  function getStringHashCode(str) {
    var hash = 0;
    var length = str.length;
    var inductionVariable = 0;
    var last = length - 1 | 0;
    if (inductionVariable <= last)
      do {
        var i = inductionVariable;
        inductionVariable = inductionVariable + 1 | 0;
        // Inline function 'kotlin.js.asDynamic' call
        var code = str.charCodeAt(i);
        hash = imul(hash, 31) + code | 0;
      }
       while (!(i === last));
    return hash;
  }
  function getBigIntHashCode(value) {
    var shiftNumber = BigInt(32);
    var MASK = BigInt(4.294967295E9);
    var bigNumber = value < 0 ? -value : value;
    var hashCode = 0;
    var signum = value < 0 ? -1 : 1;
    while (bigNumber != 0) {
      // Inline function 'kotlin.js.unsafeCast' call
      var chunk = Number(bigNumber & MASK);
      hashCode = imul(31, hashCode) + chunk | 0;
      bigNumber = bigNumber >> shiftNumber;
    }
    return imul(hashCode, signum);
  }
  function getSymbolHashCode(value) {
    var hashCodeMap = symbolIsSharable(value) ? getSymbolMap() : getSymbolWeakMap();
    var cachedHashCode = hashCodeMap.get(value);
    if (cachedHashCode !== VOID)
      return cachedHashCode;
    var hash = calculateRandomHash();
    hashCodeMap.set(value, hash);
    return hash;
  }
  function symbolIsSharable(symbol) {
    return Symbol.keyFor(symbol) != VOID;
  }
  function getSymbolMap() {
    if (symbolMap === VOID) {
      symbolMap = new Map();
    }
    return symbolMap;
  }
  function getSymbolWeakMap() {
    if (symbolWeakMap === VOID) {
      symbolWeakMap = new WeakMap();
    }
    return symbolWeakMap;
  }
  var symbolMap;
  var symbolWeakMap;
  function equals(obj1, obj2) {
    if (obj1 == null) {
      return obj2 == null;
    }
    if (obj2 == null) {
      return false;
    }
    if (typeof obj1 === 'object' ? typeof obj1.equals === 'function' : false) {
      return obj1.equals(obj2);
    }
    if (obj1 !== obj1) {
      return obj2 !== obj2;
    }
    if (typeof obj1 === 'number' ? typeof obj2 === 'number' : false) {
      var tmp;
      if (obj1 === obj2) {
        var tmp_0;
        if (obj1 !== 0) {
          tmp_0 = true;
        } else {
          // Inline function 'kotlin.js.asDynamic' call
          var tmp_1 = 1 / obj1;
          // Inline function 'kotlin.js.asDynamic' call
          tmp_0 = tmp_1 === 1 / obj2;
        }
        tmp = tmp_0;
      } else {
        tmp = false;
      }
      return tmp;
    }
    return obj1 === obj2;
  }
  function unboxIntrinsic(x) {
    var message = 'Should be lowered';
    throw IllegalStateException_init_$Create$_0(toString_1(message));
  }
  function captureStack(instance, constructorFunction) {
    if (Error.captureStackTrace != null) {
      Error.captureStackTrace(instance, constructorFunction);
    } else {
      // Inline function 'kotlin.js.asDynamic' call
      instance.stack = (new Error()).stack;
    }
  }
  function protoOf(constructor) {
    return constructor.prototype;
  }
  function defineProp(obj, name, getter, setter) {
    return Object.defineProperty(obj, name, {configurable: true, get: getter, set: setter});
  }
  function objectCreate(proto) {
    return Object.create(proto);
  }
  function extendThrowable(this_, message, cause) {
    Error.call(this_);
    setPropertiesToThrowableInstance(this_, message, cause);
  }
  function setPropertiesToThrowableInstance(this_, message, cause) {
    var errorInfo = calculateErrorInfo(Object.getPrototypeOf(this_));
    if ((errorInfo & 1) === 0) {
      var tmp;
      if (message == null) {
        var tmp_0;
        if (!(message === null)) {
          var tmp1_elvis_lhs = cause == null ? null : cause.toString();
          tmp_0 = tmp1_elvis_lhs == null ? VOID : tmp1_elvis_lhs;
        } else {
          tmp_0 = VOID;
        }
        tmp = tmp_0;
      } else {
        tmp = message;
      }
      this_.message = tmp;
    }
    if ((errorInfo & 2) === 0) {
      this_.cause = cause;
    }
    this_.name = Object.getPrototypeOf(this_).constructor.name;
  }
  function ensureNotNull(v) {
    var tmp;
    if (v == null) {
      THROW_NPE();
    } else {
      tmp = v;
    }
    return tmp;
  }
  function THROW_NPE() {
    throw NullPointerException_init_$Create$();
  }
  function THROW_CCE() {
    throw ClassCastException_init_$Create$();
  }
  function throwUninitializedPropertyAccessException(name) {
    throw UninitializedPropertyAccessException_init_$Create$_0('lateinit property ' + name + ' has not been initialized');
  }
  function lazy(initializer) {
    return new UnsafeLazyImpl(initializer);
  }
  function arrayCopyResize(source, newSize, defaultValue) {
    // Inline function 'kotlin.js.unsafeCast' call
    var result = source.slice(0, newSize);
    // Inline function 'kotlin.copyArrayType' call
    if (source.$type$ !== undefined) {
      result.$type$ = source.$type$;
    }
    var index = source.length;
    if (newSize > index) {
      // Inline function 'kotlin.js.asDynamic' call
      result.length = newSize;
      while (index < newSize) {
        var tmp0 = index;
        index = tmp0 + 1 | 0;
        result[tmp0] = defaultValue;
      }
    }
    return result;
  }
  function fillFrom(src, dst) {
    var srcLen = src.length;
    var dstLen = dst.length;
    var index = 0;
    // Inline function 'kotlin.js.unsafeCast' call
    var arr = dst;
    while (index < srcLen ? index < dstLen : false) {
      var tmp = index;
      var tmp0 = index;
      index = tmp0 + 1 | 0;
      arr[tmp] = src[tmp0];
    }
    return dst;
  }
  function Companion_4() {
    Companion_instance_4 = this;
    this.MIN_VALUE_1 = new Long(0, -2147483648);
    this.MAX_VALUE_1 = new Long(-1, 2147483647);
    this.SIZE_BYTES_1 = 8;
    this.SIZE_BITS_1 = 64;
  }
  var Companion_instance_4;
  function Companion_getInstance_4() {
    if (Companion_instance_4 == null)
      new Companion_4();
    return Companion_instance_4;
  }
  function Long(low, high) {
    Companion_getInstance_4();
    Number_0.call(this);
    this.low_1 = low;
    this.high_1 = high;
  }
  protoOf(Long).compareTo_222nlo_k$ = function (other) {
    return compare(this, other);
  };
  protoOf(Long).compareTo_hpufkf_k$ = function (other) {
    return this.compareTo_222nlo_k$(other instanceof Long ? other : THROW_CCE());
  };
  protoOf(Long).plus_gdf42y_k$ = function (other) {
    return add(this, other);
  };
  protoOf(Long).minus_eruey4_k$ = function (other) {
    return subtract(this, other);
  };
  protoOf(Long).div_c9tht9_k$ = function (other) {
    return divide(this, other);
  };
  protoOf(Long).unaryMinus_6uz0qp_k$ = function () {
    return this.inv_28kx_k$().plus_gdf42y_k$(new Long(1, 0));
  };
  protoOf(Long).and_5hkqyb_k$ = function (other) {
    return new Long(this.low_1 & other.low_1, this.high_1 & other.high_1);
  };
  protoOf(Long).inv_28kx_k$ = function () {
    return new Long(~this.low_1, ~this.high_1);
  };
  protoOf(Long).toInt_1tsl84_k$ = function () {
    return this.low_1;
  };
  protoOf(Long).toDouble_ygsx0s_k$ = function () {
    return toNumber(this);
  };
  protoOf(Long).valueOf = function () {
    return this.toDouble_ygsx0s_k$();
  };
  protoOf(Long).equals = function (other) {
    var tmp;
    if (other instanceof Long) {
      tmp = equalsLong(this, other);
    } else {
      tmp = false;
    }
    return tmp;
  };
  protoOf(Long).hashCode = function () {
    return hashCode_0(this);
  };
  protoOf(Long).toString = function () {
    return toStringImpl(this, 10);
  };
  function get_ZERO() {
    _init_properties_longjs_kt__tqrzid();
    return ZERO;
  }
  var ZERO;
  function get_ONE() {
    _init_properties_longjs_kt__tqrzid();
    return ONE;
  }
  var ONE;
  function get_NEG_ONE() {
    _init_properties_longjs_kt__tqrzid();
    return NEG_ONE;
  }
  var NEG_ONE;
  function get_MAX_VALUE() {
    _init_properties_longjs_kt__tqrzid();
    return MAX_VALUE;
  }
  var MAX_VALUE;
  function get_MIN_VALUE() {
    _init_properties_longjs_kt__tqrzid();
    return MIN_VALUE;
  }
  var MIN_VALUE;
  function get_TWO_PWR_24_() {
    _init_properties_longjs_kt__tqrzid();
    return TWO_PWR_24_;
  }
  var TWO_PWR_24_;
  function compare(_this__u8e3s4, other) {
    _init_properties_longjs_kt__tqrzid();
    if (equalsLong(_this__u8e3s4, other)) {
      return 0;
    }
    var thisNeg = isNegative(_this__u8e3s4);
    var otherNeg = isNegative(other);
    return (thisNeg ? !otherNeg : false) ? -1 : (!thisNeg ? otherNeg : false) ? 1 : isNegative(subtract(_this__u8e3s4, other)) ? -1 : 1;
  }
  function add(_this__u8e3s4, other) {
    _init_properties_longjs_kt__tqrzid();
    var a48 = _this__u8e3s4.high_1 >>> 16 | 0;
    var a32 = _this__u8e3s4.high_1 & 65535;
    var a16 = _this__u8e3s4.low_1 >>> 16 | 0;
    var a00 = _this__u8e3s4.low_1 & 65535;
    var b48 = other.high_1 >>> 16 | 0;
    var b32 = other.high_1 & 65535;
    var b16 = other.low_1 >>> 16 | 0;
    var b00 = other.low_1 & 65535;
    var c48 = 0;
    var c32 = 0;
    var c16 = 0;
    var c00 = 0;
    c00 = c00 + (a00 + b00 | 0) | 0;
    c16 = c16 + (c00 >>> 16 | 0) | 0;
    c00 = c00 & 65535;
    c16 = c16 + (a16 + b16 | 0) | 0;
    c32 = c32 + (c16 >>> 16 | 0) | 0;
    c16 = c16 & 65535;
    c32 = c32 + (a32 + b32 | 0) | 0;
    c48 = c48 + (c32 >>> 16 | 0) | 0;
    c32 = c32 & 65535;
    c48 = c48 + (a48 + b48 | 0) | 0;
    c48 = c48 & 65535;
    return new Long(c16 << 16 | c00, c48 << 16 | c32);
  }
  function subtract(_this__u8e3s4, other) {
    _init_properties_longjs_kt__tqrzid();
    return add(_this__u8e3s4, other.unaryMinus_6uz0qp_k$());
  }
  function multiply(_this__u8e3s4, other) {
    _init_properties_longjs_kt__tqrzid();
    if (isZero(_this__u8e3s4)) {
      return get_ZERO();
    } else if (isZero(other)) {
      return get_ZERO();
    }
    if (equalsLong(_this__u8e3s4, get_MIN_VALUE())) {
      return isOdd(other) ? get_MIN_VALUE() : get_ZERO();
    } else if (equalsLong(other, get_MIN_VALUE())) {
      return isOdd(_this__u8e3s4) ? get_MIN_VALUE() : get_ZERO();
    }
    if (isNegative(_this__u8e3s4)) {
      var tmp;
      if (isNegative(other)) {
        tmp = multiply(negate(_this__u8e3s4), negate(other));
      } else {
        tmp = negate(multiply(negate(_this__u8e3s4), other));
      }
      return tmp;
    } else if (isNegative(other)) {
      return negate(multiply(_this__u8e3s4, negate(other)));
    }
    if (lessThan(_this__u8e3s4, get_TWO_PWR_24_()) ? lessThan(other, get_TWO_PWR_24_()) : false) {
      return fromNumber(toNumber(_this__u8e3s4) * toNumber(other));
    }
    var a48 = _this__u8e3s4.high_1 >>> 16 | 0;
    var a32 = _this__u8e3s4.high_1 & 65535;
    var a16 = _this__u8e3s4.low_1 >>> 16 | 0;
    var a00 = _this__u8e3s4.low_1 & 65535;
    var b48 = other.high_1 >>> 16 | 0;
    var b32 = other.high_1 & 65535;
    var b16 = other.low_1 >>> 16 | 0;
    var b00 = other.low_1 & 65535;
    var c48 = 0;
    var c32 = 0;
    var c16 = 0;
    var c00 = 0;
    c00 = c00 + imul(a00, b00) | 0;
    c16 = c16 + (c00 >>> 16 | 0) | 0;
    c00 = c00 & 65535;
    c16 = c16 + imul(a16, b00) | 0;
    c32 = c32 + (c16 >>> 16 | 0) | 0;
    c16 = c16 & 65535;
    c16 = c16 + imul(a00, b16) | 0;
    c32 = c32 + (c16 >>> 16 | 0) | 0;
    c16 = c16 & 65535;
    c32 = c32 + imul(a32, b00) | 0;
    c48 = c48 + (c32 >>> 16 | 0) | 0;
    c32 = c32 & 65535;
    c32 = c32 + imul(a16, b16) | 0;
    c48 = c48 + (c32 >>> 16 | 0) | 0;
    c32 = c32 & 65535;
    c32 = c32 + imul(a00, b32) | 0;
    c48 = c48 + (c32 >>> 16 | 0) | 0;
    c32 = c32 & 65535;
    c48 = c48 + (((imul(a48, b00) + imul(a32, b16) | 0) + imul(a16, b32) | 0) + imul(a00, b48) | 0) | 0;
    c48 = c48 & 65535;
    return new Long(c16 << 16 | c00, c48 << 16 | c32);
  }
  function divide(_this__u8e3s4, other) {
    _init_properties_longjs_kt__tqrzid();
    if (isZero(other)) {
      throw Exception_init_$Create$_0('division by zero');
    } else if (isZero(_this__u8e3s4)) {
      return get_ZERO();
    }
    if (equalsLong(_this__u8e3s4, get_MIN_VALUE())) {
      if (equalsLong(other, get_ONE()) ? true : equalsLong(other, get_NEG_ONE())) {
        return get_MIN_VALUE();
      } else if (equalsLong(other, get_MIN_VALUE())) {
        return get_ONE();
      } else {
        var halfThis = shiftRight(_this__u8e3s4, 1);
        var approx = shiftLeft(halfThis.div_c9tht9_k$(other), 1);
        if (equalsLong(approx, get_ZERO())) {
          return isNegative(other) ? get_ONE() : get_NEG_ONE();
        } else {
          var rem = subtract(_this__u8e3s4, multiply(other, approx));
          return add(approx, rem.div_c9tht9_k$(other));
        }
      }
    } else if (equalsLong(other, get_MIN_VALUE())) {
      return get_ZERO();
    }
    if (isNegative(_this__u8e3s4)) {
      var tmp;
      if (isNegative(other)) {
        tmp = negate(_this__u8e3s4).div_c9tht9_k$(negate(other));
      } else {
        tmp = negate(negate(_this__u8e3s4).div_c9tht9_k$(other));
      }
      return tmp;
    } else if (isNegative(other)) {
      return negate(_this__u8e3s4.div_c9tht9_k$(negate(other)));
    }
    var res = get_ZERO();
    var rem_0 = _this__u8e3s4;
    while (greaterThanOrEqual(rem_0, other)) {
      var approxDouble = toNumber(rem_0) / toNumber(other);
      var approx2 = Math.max(1.0, Math.floor(approxDouble));
      var log2 = Math.ceil(Math.log(approx2) / Math.LN2);
      var delta = log2 <= 48.0 ? 1.0 : Math.pow(2.0, log2 - 48);
      var approxRes = fromNumber(approx2);
      var approxRem = multiply(approxRes, other);
      while (isNegative(approxRem) ? true : greaterThan(approxRem, rem_0)) {
        approx2 = approx2 - delta;
        approxRes = fromNumber(approx2);
        approxRem = multiply(approxRes, other);
      }
      if (isZero(approxRes)) {
        approxRes = get_ONE();
      }
      res = add(res, approxRes);
      rem_0 = subtract(rem_0, approxRem);
    }
    return res;
  }
  function shiftLeft(_this__u8e3s4, numBits) {
    _init_properties_longjs_kt__tqrzid();
    var numBits_0 = numBits & 63;
    if (numBits_0 === 0) {
      return _this__u8e3s4;
    } else {
      if (numBits_0 < 32) {
        return new Long(_this__u8e3s4.low_1 << numBits_0, _this__u8e3s4.high_1 << numBits_0 | (_this__u8e3s4.low_1 >>> (32 - numBits_0 | 0) | 0));
      } else {
        return new Long(0, _this__u8e3s4.low_1 << (numBits_0 - 32 | 0));
      }
    }
  }
  function shiftRight(_this__u8e3s4, numBits) {
    _init_properties_longjs_kt__tqrzid();
    var numBits_0 = numBits & 63;
    if (numBits_0 === 0) {
      return _this__u8e3s4;
    } else {
      if (numBits_0 < 32) {
        return new Long(_this__u8e3s4.low_1 >>> numBits_0 | 0 | _this__u8e3s4.high_1 << (32 - numBits_0 | 0), _this__u8e3s4.high_1 >> numBits_0);
      } else {
        return new Long(_this__u8e3s4.high_1 >> (numBits_0 - 32 | 0), _this__u8e3s4.high_1 >= 0 ? 0 : -1);
      }
    }
  }
  function toNumber(_this__u8e3s4) {
    _init_properties_longjs_kt__tqrzid();
    return _this__u8e3s4.high_1 * 4.294967296E9 + getLowBitsUnsigned(_this__u8e3s4);
  }
  function equalsLong(_this__u8e3s4, other) {
    _init_properties_longjs_kt__tqrzid();
    return _this__u8e3s4.high_1 === other.high_1 ? _this__u8e3s4.low_1 === other.low_1 : false;
  }
  function hashCode_0(l) {
    _init_properties_longjs_kt__tqrzid();
    return l.low_1 ^ l.high_1;
  }
  function toStringImpl(_this__u8e3s4, radix) {
    _init_properties_longjs_kt__tqrzid();
    if (radix < 2 ? true : 36 < radix) {
      throw Exception_init_$Create$_0('radix out of range: ' + radix);
    }
    if (isZero(_this__u8e3s4)) {
      return '0';
    }
    if (isNegative(_this__u8e3s4)) {
      if (equalsLong(_this__u8e3s4, get_MIN_VALUE())) {
        var radixLong = fromInt(radix);
        var div = _this__u8e3s4.div_c9tht9_k$(radixLong);
        var rem = subtract(multiply(div, radixLong), _this__u8e3s4).toInt_1tsl84_k$();
        var tmp = toStringImpl(div, radix);
        // Inline function 'kotlin.js.unsafeCast' call
        // Inline function 'kotlin.js.asDynamic' call
        return tmp + rem.toString(radix);
      } else {
        return '-' + toStringImpl(negate(_this__u8e3s4), radix);
      }
    }
    var digitsPerTime = radix === 2 ? 31 : radix <= 10 ? 9 : radix <= 21 ? 7 : radix <= 35 ? 6 : 5;
    var radixToPower = fromNumber(Math.pow(radix, digitsPerTime));
    var rem_0 = _this__u8e3s4;
    var result = '';
    while (true) {
      var remDiv = rem_0.div_c9tht9_k$(radixToPower);
      var intval = subtract(rem_0, multiply(remDiv, radixToPower)).toInt_1tsl84_k$();
      // Inline function 'kotlin.js.unsafeCast' call
      // Inline function 'kotlin.js.asDynamic' call
      var digits = intval.toString(radix);
      rem_0 = remDiv;
      if (isZero(rem_0)) {
        return digits + result;
      } else {
        while (digits.length < digitsPerTime) {
          digits = '0' + digits;
        }
        result = digits + result;
      }
    }
  }
  function fromInt(value) {
    _init_properties_longjs_kt__tqrzid();
    return new Long(value, value < 0 ? -1 : 0);
  }
  function isNegative(_this__u8e3s4) {
    _init_properties_longjs_kt__tqrzid();
    return _this__u8e3s4.high_1 < 0;
  }
  function isZero(_this__u8e3s4) {
    _init_properties_longjs_kt__tqrzid();
    return _this__u8e3s4.high_1 === 0 ? _this__u8e3s4.low_1 === 0 : false;
  }
  function isOdd(_this__u8e3s4) {
    _init_properties_longjs_kt__tqrzid();
    return (_this__u8e3s4.low_1 & 1) === 1;
  }
  function negate(_this__u8e3s4) {
    _init_properties_longjs_kt__tqrzid();
    return _this__u8e3s4.unaryMinus_6uz0qp_k$();
  }
  function lessThan(_this__u8e3s4, other) {
    _init_properties_longjs_kt__tqrzid();
    return compare(_this__u8e3s4, other) < 0;
  }
  function fromNumber(value) {
    _init_properties_longjs_kt__tqrzid();
    if (isNaN_0(value)) {
      return get_ZERO();
    } else if (value <= -9.223372036854776E18) {
      return get_MIN_VALUE();
    } else if (value + 1 >= 9.223372036854776E18) {
      return get_MAX_VALUE();
    } else if (value < 0.0) {
      return negate(fromNumber(-value));
    } else {
      var twoPwr32 = 4.294967296E9;
      // Inline function 'kotlin.js.jsBitwiseOr' call
      var tmp = value % twoPwr32 | 0;
      // Inline function 'kotlin.js.jsBitwiseOr' call
      var tmp$ret$1 = value / twoPwr32 | 0;
      return new Long(tmp, tmp$ret$1);
    }
  }
  function greaterThan(_this__u8e3s4, other) {
    _init_properties_longjs_kt__tqrzid();
    return compare(_this__u8e3s4, other) > 0;
  }
  function greaterThanOrEqual(_this__u8e3s4, other) {
    _init_properties_longjs_kt__tqrzid();
    return compare(_this__u8e3s4, other) >= 0;
  }
  function getLowBitsUnsigned(_this__u8e3s4) {
    _init_properties_longjs_kt__tqrzid();
    return _this__u8e3s4.low_1 >= 0 ? _this__u8e3s4.low_1 : 4.294967296E9 + _this__u8e3s4.low_1;
  }
  var properties_initialized_longjs_kt_5aju7t;
  function _init_properties_longjs_kt__tqrzid() {
    if (!properties_initialized_longjs_kt_5aju7t) {
      properties_initialized_longjs_kt_5aju7t = true;
      ZERO = fromInt(0);
      ONE = fromInt(1);
      NEG_ONE = fromInt(-1);
      MAX_VALUE = new Long(-1, 2147483647);
      MIN_VALUE = new Long(0, -2147483648);
      TWO_PWR_24_ = fromInt(16777216);
    }
  }
  function classMeta(name, defaultConstructor, associatedObjectKey, associatedObjects, suspendArity) {
    return createMetadata('class', name, defaultConstructor, associatedObjectKey, associatedObjects, suspendArity, null);
  }
  function createMetadata(kind, name, defaultConstructor, associatedObjectKey, associatedObjects, suspendArity, iid) {
    var undef = VOID;
    return {kind: kind, simpleName: name, associatedObjectKey: associatedObjectKey, associatedObjects: associatedObjects, suspendArity: suspendArity, $kClass$: undef, defaultConstructor: defaultConstructor, iid: iid};
  }
  function setMetadataFor(ctor, name, metadataConstructor, parent, interfaces, defaultConstructor, associatedObjectKey, associatedObjects, suspendArity) {
    if (!(parent == null)) {
      ctor.prototype = Object.create(parent.prototype);
      ctor.prototype.constructor = ctor;
    }
    var metadata = metadataConstructor(name, defaultConstructor, associatedObjectKey, associatedObjects, suspendArity == null ? [] : suspendArity);
    ctor.$metadata$ = metadata;
    if (!(interfaces == null)) {
      var receiver = !(metadata.iid == null) ? ctor : ctor.prototype;
      receiver.$imask$ = implement(interfaces);
    }
  }
  function interfaceMeta(name, defaultConstructor, associatedObjectKey, associatedObjects, suspendArity) {
    return createMetadata('interface', name, defaultConstructor, associatedObjectKey, associatedObjects, suspendArity, generateInterfaceId());
  }
  function generateInterfaceId() {
    if (iid === VOID) {
      iid = 0;
    }
    // Inline function 'kotlin.js.unsafeCast' call
    iid = iid + 1 | 0;
    // Inline function 'kotlin.js.unsafeCast' call
    return iid;
  }
  var iid;
  function objectMeta(name, defaultConstructor, associatedObjectKey, associatedObjects, suspendArity) {
    return createMetadata('object', name, defaultConstructor, associatedObjectKey, associatedObjects, suspendArity, null);
  }
  function numberToInt(a) {
    var tmp;
    if (a instanceof Long) {
      tmp = a.toInt_1tsl84_k$();
    } else {
      tmp = doubleToInt(a);
    }
    return tmp;
  }
  function doubleToInt(a) {
    var tmp;
    if (a > 2.147483647E9) {
      tmp = 2147483647;
    } else if (a < -2.147483648E9) {
      tmp = -2147483648;
    } else {
      // Inline function 'kotlin.js.jsBitwiseOr' call
      tmp = a | 0;
    }
    return tmp;
  }
  function numberToDouble(a) {
    // Inline function 'kotlin.js.unsafeCast' call
    return +a;
  }
  function toShort(a) {
    // Inline function 'kotlin.js.unsafeCast' call
    return a << 16 >> 16;
  }
  function numberToLong(a) {
    var tmp;
    if (a instanceof Long) {
      tmp = a;
    } else {
      tmp = fromNumber(a);
    }
    return tmp;
  }
  function numberToChar(a) {
    // Inline function 'kotlin.toUShort' call
    var this_0 = numberToInt(a);
    var tmp$ret$0 = _UShort___init__impl__jigrne(toShort(this_0));
    return _Char___init__impl__6a9atx_0(tmp$ret$0);
  }
  function toLong(a) {
    return fromInt(a);
  }
  function numberRangeToNumber(start, endInclusive) {
    return new IntRange(start, endInclusive);
  }
  function get_propertyRefClassMetadataCache() {
    _init_properties_reflectRuntime_kt__5r4uu3();
    return propertyRefClassMetadataCache;
  }
  var propertyRefClassMetadataCache;
  function metadataObject() {
    _init_properties_reflectRuntime_kt__5r4uu3();
    return classMeta(VOID, VOID, VOID, VOID, VOID);
  }
  function getPropertyCallableRef(name, paramCount, superType, getter, setter) {
    _init_properties_reflectRuntime_kt__5r4uu3();
    getter.get = getter;
    getter.set = setter;
    getter.callableName = name;
    // Inline function 'kotlin.js.unsafeCast' call
    return getPropertyRefClass(getter, getKPropMetadata(paramCount, setter), getInterfaceMaskFor(getter, superType));
  }
  function getPropertyRefClass(obj, metadata, imask) {
    _init_properties_reflectRuntime_kt__5r4uu3();
    obj.$metadata$ = metadata;
    obj.constructor = obj;
    obj.$imask$ = imask;
    return obj;
  }
  function getKPropMetadata(paramCount, setter) {
    _init_properties_reflectRuntime_kt__5r4uu3();
    return get_propertyRefClassMetadataCache()[paramCount][setter == null ? 0 : 1];
  }
  function getInterfaceMaskFor(obj, superType) {
    _init_properties_reflectRuntime_kt__5r4uu3();
    var tmp0_elvis_lhs = obj.$imask$;
    var tmp;
    if (tmp0_elvis_lhs == null) {
      // Inline function 'kotlin.arrayOf' call
      // Inline function 'kotlin.js.unsafeCast' call
      // Inline function 'kotlin.js.asDynamic' call
      var tmp$ret$2 = [superType];
      tmp = implement(tmp$ret$2);
    } else {
      tmp = tmp0_elvis_lhs;
    }
    return tmp;
  }
  var properties_initialized_reflectRuntime_kt_inkhwd;
  function _init_properties_reflectRuntime_kt__5r4uu3() {
    if (!properties_initialized_reflectRuntime_kt_inkhwd) {
      properties_initialized_reflectRuntime_kt_inkhwd = true;
      // Inline function 'kotlin.arrayOf' call
      // Inline function 'kotlin.arrayOf' call
      // Inline function 'kotlin.js.unsafeCast' call
      // Inline function 'kotlin.js.asDynamic' call
      var tmp = [metadataObject(), metadataObject()];
      // Inline function 'kotlin.arrayOf' call
      // Inline function 'kotlin.js.unsafeCast' call
      // Inline function 'kotlin.js.asDynamic' call
      var tmp_0 = [metadataObject(), metadataObject()];
      // Inline function 'kotlin.arrayOf' call
      // Inline function 'kotlin.js.unsafeCast' call
      // Inline function 'kotlin.js.asDynamic' call
      // Inline function 'kotlin.js.unsafeCast' call
      // Inline function 'kotlin.js.asDynamic' call
      propertyRefClassMetadataCache = [tmp, tmp_0, [metadataObject(), metadataObject()]];
    }
  }
  function isArrayish(o) {
    return isJsArray(o) ? true : isView(o);
  }
  function isJsArray(obj) {
    // Inline function 'kotlin.js.unsafeCast' call
    return Array.isArray(obj);
  }
  function isInterface(obj, iface) {
    return isInterfaceImpl(obj, iface.$metadata$.iid);
  }
  function isInterfaceImpl(obj, iface) {
    // Inline function 'kotlin.js.unsafeCast' call
    var tmp0_elvis_lhs = obj.$imask$;
    var tmp;
    if (tmp0_elvis_lhs == null) {
      return false;
    } else {
      tmp = tmp0_elvis_lhs;
    }
    var mask = tmp;
    return isBitSet(mask, iface);
  }
  function isArray(obj) {
    var tmp;
    if (isJsArray(obj)) {
      // Inline function 'kotlin.js.asDynamic' call
      tmp = !obj.$type$;
    } else {
      tmp = false;
    }
    return tmp;
  }
  function isNumber(a) {
    var tmp;
    if (typeof a === 'number') {
      tmp = true;
    } else {
      tmp = a instanceof Long;
    }
    return tmp;
  }
  function isComparable(value) {
    var type = typeof value;
    return ((type === 'string' ? true : type === 'boolean') ? true : isNumber(value)) ? true : isInterface(value, Comparable);
  }
  function isCharSequence(value) {
    return typeof value === 'string' ? true : isInterface(value, CharSequence);
  }
  function calculateErrorInfo(proto) {
    var tmp0_safe_receiver = proto.constructor;
    var metadata = tmp0_safe_receiver == null ? null : tmp0_safe_receiver.$metadata$;
    var tmp2_safe_receiver = metadata == null ? null : metadata.errorInfo;
    if (tmp2_safe_receiver == null)
      null;
    else {
      // Inline function 'kotlin.let' call
      // Inline function 'kotlin.contracts.contract' call
      return tmp2_safe_receiver;
    }
    var result = 0;
    if (hasProp(proto, 'message'))
      result = result | 1;
    if (hasProp(proto, 'cause'))
      result = result | 2;
    if (!(result === 3)) {
      var parentProto = getPrototypeOf(proto);
      if (parentProto != Error.prototype) {
        result = result | calculateErrorInfo(parentProto);
      }
    }
    if (!(metadata == null)) {
      metadata.errorInfo = result;
    }
    return result;
  }
  function hasProp(proto, propName) {
    return proto.hasOwnProperty(propName);
  }
  function getPrototypeOf(obj) {
    return Object.getPrototypeOf(obj);
  }
  function get_VOID() {
    _init_properties_void_kt__3zg9as();
    return VOID;
  }
  var VOID;
  var properties_initialized_void_kt_e4ret2;
  function _init_properties_void_kt__3zg9as() {
    if (!properties_initialized_void_kt_e4ret2) {
      properties_initialized_void_kt_e4ret2 = true;
      VOID = void 0;
    }
  }
  function fill(_this__u8e3s4, element, fromIndex, toIndex) {
    fromIndex = fromIndex === VOID ? 0 : fromIndex;
    toIndex = toIndex === VOID ? _this__u8e3s4.length : toIndex;
    Companion_instance_5.checkRangeIndexes_a38xj7_k$(fromIndex, toIndex, _this__u8e3s4.length);
    // Inline function 'kotlin.js.nativeFill' call
    // Inline function 'kotlin.js.asDynamic' call
    _this__u8e3s4.fill(element, fromIndex, toIndex);
  }
  function copyOf(_this__u8e3s4, newSize) {
    // Inline function 'kotlin.require' call
    // Inline function 'kotlin.contracts.contract' call
    if (!(newSize >= 0)) {
      // Inline function 'kotlin.collections.copyOf.<anonymous>' call
      var message = 'Invalid new array size: ' + newSize + '.';
      throw IllegalArgumentException_init_$Create$_0(toString_1(message));
    }
    // Inline function 'withType' call
    var type = 'LongArray';
    var array = arrayCopyResize(_this__u8e3s4, newSize, new Long(0, 0));
    array.$type$ = type;
    return array;
  }
  function copyOf_0(_this__u8e3s4, newSize) {
    // Inline function 'kotlin.require' call
    // Inline function 'kotlin.contracts.contract' call
    if (!(newSize >= 0)) {
      // Inline function 'kotlin.collections.copyOf.<anonymous>' call
      var message = 'Invalid new array size: ' + newSize + '.';
      throw IllegalArgumentException_init_$Create$_0(toString_1(message));
    }
    return fillFrom(_this__u8e3s4, new Float64Array(newSize));
  }
  function asList(_this__u8e3s4) {
    // Inline function 'kotlin.js.unsafeCast' call
    // Inline function 'kotlin.js.asDynamic' call
    return new ArrayList(_this__u8e3s4);
  }
  function sort_0(_this__u8e3s4) {
    if (_this__u8e3s4.length > 1) {
      sortArray(_this__u8e3s4);
    }
  }
  function sortWith_0(_this__u8e3s4, comparator) {
    if (_this__u8e3s4.length > 1) {
      sortArrayWith(_this__u8e3s4, comparator);
    }
  }
  function copyOf_1(_this__u8e3s4, newSize) {
    // Inline function 'kotlin.require' call
    // Inline function 'kotlin.contracts.contract' call
    if (!(newSize >= 0)) {
      // Inline function 'kotlin.collections.copyOf.<anonymous>' call
      var message = 'Invalid new array size: ' + newSize + '.';
      throw IllegalArgumentException_init_$Create$_0(toString_1(message));
    }
    return fillFrom(_this__u8e3s4, new Int32Array(newSize));
  }
  function copyOf_2(_this__u8e3s4, newSize) {
    // Inline function 'kotlin.require' call
    // Inline function 'kotlin.contracts.contract' call
    if (!(newSize >= 0)) {
      // Inline function 'kotlin.collections.copyOf.<anonymous>' call
      var message = 'Invalid new array size: ' + newSize + '.';
      throw IllegalArgumentException_init_$Create$_0(toString_1(message));
    }
    return arrayCopyResize(_this__u8e3s4, newSize, null);
  }
  function isDigitImpl(_this__u8e3s4) {
    return digitToIntImpl(_this__u8e3s4) >= 0;
  }
  function digitToIntImpl(_this__u8e3s4) {
    // Inline function 'kotlin.code' call
    var ch = Char__toInt_impl_vasixd(_this__u8e3s4);
    var index = binarySearchRange(Digit_getInstance().rangeStart_1, ch);
    var diff = ch - Digit_getInstance().rangeStart_1[index] | 0;
    return diff < 10 ? diff : -1;
  }
  function binarySearchRange(array, needle) {
    var bottom = 0;
    var top = array.length - 1 | 0;
    var middle = -1;
    var value = 0;
    while (bottom <= top) {
      middle = (bottom + top | 0) / 2 | 0;
      value = array[middle];
      if (needle > value)
        bottom = middle + 1 | 0;
      else if (needle === value)
        return middle;
      else
        top = middle - 1 | 0;
    }
    return middle - (needle < value ? 1 : 0) | 0;
  }
  function Digit() {
    Digit_instance = this;
    var tmp = this;
    // Inline function 'kotlin.intArrayOf' call
    tmp.rangeStart_1 = new Int32Array([48, 1632, 1776, 1984, 2406, 2534, 2662, 2790, 2918, 3046, 3174, 3302, 3430, 3558, 3664, 3792, 3872, 4160, 4240, 6112, 6160, 6470, 6608, 6784, 6800, 6992, 7088, 7232, 7248, 42528, 43216, 43264, 43472, 43504, 43600, 44016, 65296]);
  }
  var Digit_instance;
  function Digit_getInstance() {
    if (Digit_instance == null)
      new Digit();
    return Digit_instance;
  }
  function isWhitespaceImpl(_this__u8e3s4) {
    // Inline function 'kotlin.code' call
    var ch = Char__toInt_impl_vasixd(_this__u8e3s4);
    return (((9 <= ch ? ch <= 13 : false) ? true : 28 <= ch ? ch <= 32 : false) ? true : ch === 160) ? true : ch > 4096 ? (((((ch === 5760 ? true : 8192 <= ch ? ch <= 8202 : false) ? true : ch === 8232) ? true : ch === 8233) ? true : ch === 8239) ? true : ch === 8287) ? true : ch === 12288 : false;
  }
  function Exception_init_$Init$($this) {
    extendThrowable($this);
    Exception.call($this);
    return $this;
  }
  function Exception_init_$Create$() {
    var tmp = Exception_init_$Init$(objectCreate(protoOf(Exception)));
    captureStack(tmp, Exception_init_$Create$);
    return tmp;
  }
  function Exception_init_$Init$_0(message, $this) {
    extendThrowable($this, message);
    Exception.call($this);
    return $this;
  }
  function Exception_init_$Create$_0(message) {
    var tmp = Exception_init_$Init$_0(message, objectCreate(protoOf(Exception)));
    captureStack(tmp, Exception_init_$Create$_0);
    return tmp;
  }
  function Exception() {
    captureStack(this, Exception);
  }
  function IllegalArgumentException_init_$Init$($this) {
    RuntimeException_init_$Init$($this);
    IllegalArgumentException.call($this);
    return $this;
  }
  function IllegalArgumentException_init_$Create$() {
    var tmp = IllegalArgumentException_init_$Init$(objectCreate(protoOf(IllegalArgumentException)));
    captureStack(tmp, IllegalArgumentException_init_$Create$);
    return tmp;
  }
  function IllegalArgumentException_init_$Init$_0(message, $this) {
    RuntimeException_init_$Init$_0(message, $this);
    IllegalArgumentException.call($this);
    return $this;
  }
  function IllegalArgumentException_init_$Create$_0(message) {
    var tmp = IllegalArgumentException_init_$Init$_0(message, objectCreate(protoOf(IllegalArgumentException)));
    captureStack(tmp, IllegalArgumentException_init_$Create$_0);
    return tmp;
  }
  function IllegalArgumentException() {
    captureStack(this, IllegalArgumentException);
  }
  function IndexOutOfBoundsException_init_$Init$($this) {
    RuntimeException_init_$Init$($this);
    IndexOutOfBoundsException.call($this);
    return $this;
  }
  function IndexOutOfBoundsException_init_$Create$() {
    var tmp = IndexOutOfBoundsException_init_$Init$(objectCreate(protoOf(IndexOutOfBoundsException)));
    captureStack(tmp, IndexOutOfBoundsException_init_$Create$);
    return tmp;
  }
  function IndexOutOfBoundsException_init_$Init$_0(message, $this) {
    RuntimeException_init_$Init$_0(message, $this);
    IndexOutOfBoundsException.call($this);
    return $this;
  }
  function IndexOutOfBoundsException_init_$Create$_0(message) {
    var tmp = IndexOutOfBoundsException_init_$Init$_0(message, objectCreate(protoOf(IndexOutOfBoundsException)));
    captureStack(tmp, IndexOutOfBoundsException_init_$Create$_0);
    return tmp;
  }
  function IndexOutOfBoundsException() {
    captureStack(this, IndexOutOfBoundsException);
  }
  function IllegalStateException_init_$Init$($this) {
    RuntimeException_init_$Init$($this);
    IllegalStateException.call($this);
    return $this;
  }
  function IllegalStateException_init_$Create$() {
    var tmp = IllegalStateException_init_$Init$(objectCreate(protoOf(IllegalStateException)));
    captureStack(tmp, IllegalStateException_init_$Create$);
    return tmp;
  }
  function IllegalStateException_init_$Init$_0(message, $this) {
    RuntimeException_init_$Init$_0(message, $this);
    IllegalStateException.call($this);
    return $this;
  }
  function IllegalStateException_init_$Create$_0(message) {
    var tmp = IllegalStateException_init_$Init$_0(message, objectCreate(protoOf(IllegalStateException)));
    captureStack(tmp, IllegalStateException_init_$Create$_0);
    return tmp;
  }
  function IllegalStateException() {
    captureStack(this, IllegalStateException);
  }
  function UnsupportedOperationException_init_$Init$($this) {
    RuntimeException_init_$Init$($this);
    UnsupportedOperationException.call($this);
    return $this;
  }
  function UnsupportedOperationException_init_$Create$() {
    var tmp = UnsupportedOperationException_init_$Init$(objectCreate(protoOf(UnsupportedOperationException)));
    captureStack(tmp, UnsupportedOperationException_init_$Create$);
    return tmp;
  }
  function UnsupportedOperationException_init_$Init$_0(message, $this) {
    RuntimeException_init_$Init$_0(message, $this);
    UnsupportedOperationException.call($this);
    return $this;
  }
  function UnsupportedOperationException_init_$Create$_0(message) {
    var tmp = UnsupportedOperationException_init_$Init$_0(message, objectCreate(protoOf(UnsupportedOperationException)));
    captureStack(tmp, UnsupportedOperationException_init_$Create$_0);
    return tmp;
  }
  function UnsupportedOperationException() {
    captureStack(this, UnsupportedOperationException);
  }
  function RuntimeException_init_$Init$($this) {
    Exception_init_$Init$($this);
    RuntimeException.call($this);
    return $this;
  }
  function RuntimeException_init_$Create$() {
    var tmp = RuntimeException_init_$Init$(objectCreate(protoOf(RuntimeException)));
    captureStack(tmp, RuntimeException_init_$Create$);
    return tmp;
  }
  function RuntimeException_init_$Init$_0(message, $this) {
    Exception_init_$Init$_0(message, $this);
    RuntimeException.call($this);
    return $this;
  }
  function RuntimeException_init_$Create$_0(message) {
    var tmp = RuntimeException_init_$Init$_0(message, objectCreate(protoOf(RuntimeException)));
    captureStack(tmp, RuntimeException_init_$Create$_0);
    return tmp;
  }
  function RuntimeException() {
    captureStack(this, RuntimeException);
  }
  function NoSuchElementException_init_$Init$($this) {
    RuntimeException_init_$Init$($this);
    NoSuchElementException.call($this);
    return $this;
  }
  function NoSuchElementException_init_$Create$() {
    var tmp = NoSuchElementException_init_$Init$(objectCreate(protoOf(NoSuchElementException)));
    captureStack(tmp, NoSuchElementException_init_$Create$);
    return tmp;
  }
  function NoSuchElementException_init_$Init$_0(message, $this) {
    RuntimeException_init_$Init$_0(message, $this);
    NoSuchElementException.call($this);
    return $this;
  }
  function NoSuchElementException_init_$Create$_0(message) {
    var tmp = NoSuchElementException_init_$Init$_0(message, objectCreate(protoOf(NoSuchElementException)));
    captureStack(tmp, NoSuchElementException_init_$Create$_0);
    return tmp;
  }
  function NoSuchElementException() {
    captureStack(this, NoSuchElementException);
  }
  function NumberFormatException_init_$Init$($this) {
    IllegalArgumentException_init_$Init$($this);
    NumberFormatException.call($this);
    return $this;
  }
  function NumberFormatException_init_$Create$() {
    var tmp = NumberFormatException_init_$Init$(objectCreate(protoOf(NumberFormatException)));
    captureStack(tmp, NumberFormatException_init_$Create$);
    return tmp;
  }
  function NumberFormatException_init_$Init$_0(message, $this) {
    IllegalArgumentException_init_$Init$_0(message, $this);
    NumberFormatException.call($this);
    return $this;
  }
  function NumberFormatException_init_$Create$_0(message) {
    var tmp = NumberFormatException_init_$Init$_0(message, objectCreate(protoOf(NumberFormatException)));
    captureStack(tmp, NumberFormatException_init_$Create$_0);
    return tmp;
  }
  function NumberFormatException() {
    captureStack(this, NumberFormatException);
  }
  function ConcurrentModificationException_init_$Init$($this) {
    RuntimeException_init_$Init$($this);
    ConcurrentModificationException.call($this);
    return $this;
  }
  function ConcurrentModificationException_init_$Create$() {
    var tmp = ConcurrentModificationException_init_$Init$(objectCreate(protoOf(ConcurrentModificationException)));
    captureStack(tmp, ConcurrentModificationException_init_$Create$);
    return tmp;
  }
  function ConcurrentModificationException() {
    captureStack(this, ConcurrentModificationException);
  }
  function ArithmeticException_init_$Init$($this) {
    RuntimeException_init_$Init$($this);
    ArithmeticException.call($this);
    return $this;
  }
  function ArithmeticException_init_$Create$() {
    var tmp = ArithmeticException_init_$Init$(objectCreate(protoOf(ArithmeticException)));
    captureStack(tmp, ArithmeticException_init_$Create$);
    return tmp;
  }
  function ArithmeticException_init_$Init$_0(message, $this) {
    RuntimeException_init_$Init$_0(message, $this);
    ArithmeticException.call($this);
    return $this;
  }
  function ArithmeticException_init_$Create$_0(message) {
    var tmp = ArithmeticException_init_$Init$_0(message, objectCreate(protoOf(ArithmeticException)));
    captureStack(tmp, ArithmeticException_init_$Create$_0);
    return tmp;
  }
  function ArithmeticException() {
    captureStack(this, ArithmeticException);
  }
  function NullPointerException_init_$Init$($this) {
    RuntimeException_init_$Init$($this);
    NullPointerException.call($this);
    return $this;
  }
  function NullPointerException_init_$Create$() {
    var tmp = NullPointerException_init_$Init$(objectCreate(protoOf(NullPointerException)));
    captureStack(tmp, NullPointerException_init_$Create$);
    return tmp;
  }
  function NullPointerException() {
    captureStack(this, NullPointerException);
  }
  function ClassCastException_init_$Init$($this) {
    RuntimeException_init_$Init$($this);
    ClassCastException.call($this);
    return $this;
  }
  function ClassCastException_init_$Create$() {
    var tmp = ClassCastException_init_$Init$(objectCreate(protoOf(ClassCastException)));
    captureStack(tmp, ClassCastException_init_$Create$);
    return tmp;
  }
  function ClassCastException() {
    captureStack(this, ClassCastException);
  }
  function UninitializedPropertyAccessException_init_$Init$($this) {
    RuntimeException_init_$Init$($this);
    UninitializedPropertyAccessException.call($this);
    return $this;
  }
  function UninitializedPropertyAccessException_init_$Create$() {
    var tmp = UninitializedPropertyAccessException_init_$Init$(objectCreate(protoOf(UninitializedPropertyAccessException)));
    captureStack(tmp, UninitializedPropertyAccessException_init_$Create$);
    return tmp;
  }
  function UninitializedPropertyAccessException_init_$Init$_0(message, $this) {
    RuntimeException_init_$Init$_0(message, $this);
    UninitializedPropertyAccessException.call($this);
    return $this;
  }
  function UninitializedPropertyAccessException_init_$Create$_0(message) {
    var tmp = UninitializedPropertyAccessException_init_$Init$_0(message, objectCreate(protoOf(UninitializedPropertyAccessException)));
    captureStack(tmp, UninitializedPropertyAccessException_init_$Create$_0);
    return tmp;
  }
  function UninitializedPropertyAccessException() {
    captureStack(this, UninitializedPropertyAccessException);
  }
  function toString_2(_this__u8e3s4, radix) {
    return toStringImpl(_this__u8e3s4, checkRadix(radix));
  }
  function AbstractCollection$toString$lambda(this$0) {
    return function (it) {
      return it === this$0 ? '(this Collection)' : toString_0(it);
    };
  }
  function AbstractCollection() {
  }
  protoOf(AbstractCollection).contains_aljjnj_k$ = function (element) {
    var tmp$ret$0;
    $l$block_0: {
      // Inline function 'kotlin.collections.any' call
      var tmp;
      if (isInterface(this, Collection)) {
        tmp = this.isEmpty_y1axqb_k$();
      } else {
        tmp = false;
      }
      if (tmp) {
        tmp$ret$0 = false;
        break $l$block_0;
      }
      var tmp0_iterator = this.iterator_jk1svi_k$();
      while (tmp0_iterator.hasNext_bitz1p_k$()) {
        var element_0 = tmp0_iterator.next_20eer_k$();
        // Inline function 'kotlin.collections.AbstractCollection.contains.<anonymous>' call
        if (equals(element_0, element)) {
          tmp$ret$0 = true;
          break $l$block_0;
        }
      }
      tmp$ret$0 = false;
    }
    return tmp$ret$0;
  };
  protoOf(AbstractCollection).containsAll_bwkf3g_k$ = function (elements) {
    var tmp$ret$0;
    $l$block_0: {
      // Inline function 'kotlin.collections.all' call
      var tmp;
      if (isInterface(elements, Collection)) {
        tmp = elements.isEmpty_y1axqb_k$();
      } else {
        tmp = false;
      }
      if (tmp) {
        tmp$ret$0 = true;
        break $l$block_0;
      }
      var tmp0_iterator = elements.iterator_jk1svi_k$();
      while (tmp0_iterator.hasNext_bitz1p_k$()) {
        var element = tmp0_iterator.next_20eer_k$();
        // Inline function 'kotlin.collections.AbstractCollection.containsAll.<anonymous>' call
        if (!this.contains_aljjnj_k$(element)) {
          tmp$ret$0 = false;
          break $l$block_0;
        }
      }
      tmp$ret$0 = true;
    }
    return tmp$ret$0;
  };
  protoOf(AbstractCollection).isEmpty_y1axqb_k$ = function () {
    return this.get_size_woubt6_k$() === 0;
  };
  protoOf(AbstractCollection).toString = function () {
    return joinToString_0(this, ', ', '[', ']', VOID, VOID, AbstractCollection$toString$lambda(this));
  };
  protoOf(AbstractCollection).toArray = function () {
    return collectionToArray(this);
  };
  function SubList_0(list, fromIndex, toIndex) {
    AbstractList.call(this);
    this.list_1 = list;
    this.fromIndex_1 = fromIndex;
    this._size_1 = 0;
    Companion_instance_5.checkRangeIndexes_a38xj7_k$(this.fromIndex_1, toIndex, this.list_1.get_size_woubt6_k$());
    this._size_1 = toIndex - this.fromIndex_1 | 0;
  }
  protoOf(SubList_0).get_c1px32_k$ = function (index) {
    Companion_instance_5.checkElementIndex_r3t1bm_k$(index, this._size_1);
    return this.list_1.get_c1px32_k$(this.fromIndex_1 + index | 0);
  };
  protoOf(SubList_0).get_size_woubt6_k$ = function () {
    return this._size_1;
  };
  function IteratorImpl_0($outer) {
    this.$this_1 = $outer;
    this.index_1 = 0;
  }
  protoOf(IteratorImpl_0).hasNext_bitz1p_k$ = function () {
    return this.index_1 < this.$this_1.get_size_woubt6_k$();
  };
  protoOf(IteratorImpl_0).next_20eer_k$ = function () {
    if (!this.hasNext_bitz1p_k$())
      throw NoSuchElementException_init_$Create$();
    var tmp1 = this.index_1;
    this.index_1 = tmp1 + 1 | 0;
    return this.$this_1.get_c1px32_k$(tmp1);
  };
  function ListIteratorImpl_0($outer, index) {
    this.$this_2 = $outer;
    IteratorImpl_0.call(this, $outer);
    Companion_instance_5.checkPositionIndex_xiph8v_k$(index, this.$this_2.get_size_woubt6_k$());
    this.index_1 = index;
  }
  protoOf(ListIteratorImpl_0).hasPrevious_qh0629_k$ = function () {
    return this.index_1 > 0;
  };
  protoOf(ListIteratorImpl_0).nextIndex_jshxun_k$ = function () {
    return this.index_1;
  };
  protoOf(ListIteratorImpl_0).previous_l2dfd5_k$ = function () {
    if (!this.hasPrevious_qh0629_k$())
      throw NoSuchElementException_init_$Create$();
    this.index_1 = this.index_1 - 1 | 0;
    return this.$this_2.get_c1px32_k$(this.index_1);
  };
  function Companion_5() {
    this.maxArraySize_1 = 2147483639;
  }
  protoOf(Companion_5).checkElementIndex_r3t1bm_k$ = function (index, size) {
    if (index < 0 ? true : index >= size) {
      throw IndexOutOfBoundsException_init_$Create$_0('index: ' + index + ', size: ' + size);
    }
  };
  protoOf(Companion_5).checkPositionIndex_xiph8v_k$ = function (index, size) {
    if (index < 0 ? true : index > size) {
      throw IndexOutOfBoundsException_init_$Create$_0('index: ' + index + ', size: ' + size);
    }
  };
  protoOf(Companion_5).checkRangeIndexes_a38xj7_k$ = function (fromIndex, toIndex, size) {
    if (fromIndex < 0 ? true : toIndex > size) {
      throw IndexOutOfBoundsException_init_$Create$_0('fromIndex: ' + fromIndex + ', toIndex: ' + toIndex + ', size: ' + size);
    }
    if (fromIndex > toIndex) {
      throw IllegalArgumentException_init_$Create$_0('fromIndex: ' + fromIndex + ' > toIndex: ' + toIndex);
    }
  };
  protoOf(Companion_5).newCapacity_jl318a_k$ = function (oldCapacity, minCapacity) {
    var newCapacity = oldCapacity + (oldCapacity >> 1) | 0;
    if ((newCapacity - minCapacity | 0) < 0)
      newCapacity = minCapacity;
    if ((newCapacity - 2147483639 | 0) > 0)
      newCapacity = minCapacity > 2147483639 ? IntCompanionObject_instance.MAX_VALUE : 2147483639;
    return newCapacity;
  };
  protoOf(Companion_5).orderedHashCode_7x61fj_k$ = function (c) {
    var hashCode_0 = 1;
    var tmp0_iterator = c.iterator_jk1svi_k$();
    while (tmp0_iterator.hasNext_bitz1p_k$()) {
      var e = tmp0_iterator.next_20eer_k$();
      var tmp = imul(31, hashCode_0);
      var tmp2_elvis_lhs = e == null ? null : hashCode(e);
      hashCode_0 = tmp + (tmp2_elvis_lhs == null ? 0 : tmp2_elvis_lhs) | 0;
    }
    return hashCode_0;
  };
  protoOf(Companion_5).orderedEquals_pczg6k_k$ = function (c, other) {
    if (!(c.get_size_woubt6_k$() === other.get_size_woubt6_k$()))
      return false;
    var otherIterator = other.iterator_jk1svi_k$();
    var tmp0_iterator = c.iterator_jk1svi_k$();
    while (tmp0_iterator.hasNext_bitz1p_k$()) {
      var elem = tmp0_iterator.next_20eer_k$();
      var elemOther = otherIterator.next_20eer_k$();
      if (!equals(elem, elemOther)) {
        return false;
      }
    }
    return true;
  };
  var Companion_instance_5;
  function Companion_getInstance_5() {
    return Companion_instance_5;
  }
  function AbstractList() {
    AbstractCollection.call(this);
  }
  protoOf(AbstractList).iterator_jk1svi_k$ = function () {
    return new IteratorImpl_0(this);
  };
  protoOf(AbstractList).indexOf_si1fv9_k$ = function (element) {
    var tmp$ret$1;
    $l$block: {
      // Inline function 'kotlin.collections.indexOfFirst' call
      var index = 0;
      var tmp0_iterator = this.iterator_jk1svi_k$();
      while (tmp0_iterator.hasNext_bitz1p_k$()) {
        var item = tmp0_iterator.next_20eer_k$();
        // Inline function 'kotlin.collections.AbstractList.indexOf.<anonymous>' call
        if (equals(item, element)) {
          tmp$ret$1 = index;
          break $l$block;
        }
        index = index + 1 | 0;
      }
      tmp$ret$1 = -1;
    }
    return tmp$ret$1;
  };
  protoOf(AbstractList).listIterator_70e65o_k$ = function (index) {
    return new ListIteratorImpl_0(this, index);
  };
  protoOf(AbstractList).subList_xle3r2_k$ = function (fromIndex, toIndex) {
    return new SubList_0(this, fromIndex, toIndex);
  };
  protoOf(AbstractList).equals = function (other) {
    if (other === this)
      return true;
    if (!(!(other == null) ? isInterface(other, List) : false))
      return false;
    return Companion_instance_5.orderedEquals_pczg6k_k$(this, other);
  };
  protoOf(AbstractList).hashCode = function () {
    return Companion_instance_5.orderedHashCode_7x61fj_k$(this);
  };
  function AbstractMap$values$1$iterator$1($entryIterator) {
    this.$entryIterator_1 = $entryIterator;
  }
  protoOf(AbstractMap$values$1$iterator$1).hasNext_bitz1p_k$ = function () {
    return this.$entryIterator_1.hasNext_bitz1p_k$();
  };
  protoOf(AbstractMap$values$1$iterator$1).next_20eer_k$ = function () {
    return this.$entryIterator_1.next_20eer_k$().get_value_j01efc_k$();
  };
  function toString_3($this, o) {
    return o === $this ? '(this Map)' : toString_0(o);
  }
  function implFindEntry($this, key) {
    var tmp$ret$1;
    $l$block: {
      // Inline function 'kotlin.collections.firstOrNull' call
      var tmp0_iterator = $this.get_entries_p20ztl_k$().iterator_jk1svi_k$();
      while (tmp0_iterator.hasNext_bitz1p_k$()) {
        var element = tmp0_iterator.next_20eer_k$();
        // Inline function 'kotlin.collections.AbstractMap.implFindEntry.<anonymous>' call
        if (equals(element.get_key_18j28a_k$(), key)) {
          tmp$ret$1 = element;
          break $l$block;
        }
      }
      tmp$ret$1 = null;
    }
    return tmp$ret$1;
  }
  function Companion_6() {
  }
  var Companion_instance_6;
  function Companion_getInstance_6() {
    return Companion_instance_6;
  }
  function AbstractMap$toString$lambda(this$0) {
    return function (it) {
      return this$0.toString_shrnxz_k$(it);
    };
  }
  function AbstractMap$values$1(this$0) {
    this.this$0__1 = this$0;
    AbstractCollection.call(this);
  }
  protoOf(AbstractMap$values$1).contains_m22g8e_k$ = function (element) {
    return this.this$0__1.containsValue_yf2ykl_k$(element);
  };
  protoOf(AbstractMap$values$1).contains_aljjnj_k$ = function (element) {
    if (!(element == null ? true : !(element == null)))
      return false;
    return this.contains_m22g8e_k$((element == null ? true : !(element == null)) ? element : THROW_CCE());
  };
  protoOf(AbstractMap$values$1).iterator_jk1svi_k$ = function () {
    var entryIterator = this.this$0__1.get_entries_p20ztl_k$().iterator_jk1svi_k$();
    return new AbstractMap$values$1$iterator$1(entryIterator);
  };
  protoOf(AbstractMap$values$1).get_size_woubt6_k$ = function () {
    return this.this$0__1.get_size_woubt6_k$();
  };
  function AbstractMap() {
    this._keys_1 = null;
    this._values_1 = null;
  }
  protoOf(AbstractMap).containsKey_aw81wo_k$ = function (key) {
    return !(implFindEntry(this, key) == null);
  };
  protoOf(AbstractMap).containsValue_yf2ykl_k$ = function (value) {
    var tmp$ret$0;
    $l$block_0: {
      // Inline function 'kotlin.collections.any' call
      var this_0 = this.get_entries_p20ztl_k$();
      var tmp;
      if (isInterface(this_0, Collection)) {
        tmp = this_0.isEmpty_y1axqb_k$();
      } else {
        tmp = false;
      }
      if (tmp) {
        tmp$ret$0 = false;
        break $l$block_0;
      }
      var tmp0_iterator = this_0.iterator_jk1svi_k$();
      while (tmp0_iterator.hasNext_bitz1p_k$()) {
        var element = tmp0_iterator.next_20eer_k$();
        // Inline function 'kotlin.collections.AbstractMap.containsValue.<anonymous>' call
        if (equals(element.get_value_j01efc_k$(), value)) {
          tmp$ret$0 = true;
          break $l$block_0;
        }
      }
      tmp$ret$0 = false;
    }
    return tmp$ret$0;
  };
  protoOf(AbstractMap).containsEntry_x9fcvg_k$ = function (entry) {
    if (!(!(entry == null) ? isInterface(entry, Entry) : false))
      return false;
    var key = entry.get_key_18j28a_k$();
    var value = entry.get_value_j01efc_k$();
    // Inline function 'kotlin.collections.get' call
    var ourValue = (isInterface(this, Map_0) ? this : THROW_CCE()).get_wei43m_k$(key);
    if (!equals(value, ourValue)) {
      return false;
    }
    var tmp;
    if (ourValue == null) {
      // Inline function 'kotlin.collections.containsKey' call
      tmp = !(isInterface(this, Map_0) ? this : THROW_CCE()).containsKey_aw81wo_k$(key);
    } else {
      tmp = false;
    }
    if (tmp) {
      return false;
    }
    return true;
  };
  protoOf(AbstractMap).equals = function (other) {
    if (other === this)
      return true;
    if (!(!(other == null) ? isInterface(other, Map_0) : false))
      return false;
    if (!(this.get_size_woubt6_k$() === other.get_size_woubt6_k$()))
      return false;
    var tmp$ret$0;
    $l$block_0: {
      // Inline function 'kotlin.collections.all' call
      var this_0 = other.get_entries_p20ztl_k$();
      var tmp;
      if (isInterface(this_0, Collection)) {
        tmp = this_0.isEmpty_y1axqb_k$();
      } else {
        tmp = false;
      }
      if (tmp) {
        tmp$ret$0 = true;
        break $l$block_0;
      }
      var tmp0_iterator = this_0.iterator_jk1svi_k$();
      while (tmp0_iterator.hasNext_bitz1p_k$()) {
        var element = tmp0_iterator.next_20eer_k$();
        // Inline function 'kotlin.collections.AbstractMap.equals.<anonymous>' call
        if (!this.containsEntry_x9fcvg_k$(element)) {
          tmp$ret$0 = false;
          break $l$block_0;
        }
      }
      tmp$ret$0 = true;
    }
    return tmp$ret$0;
  };
  protoOf(AbstractMap).get_wei43m_k$ = function (key) {
    var tmp0_safe_receiver = implFindEntry(this, key);
    return tmp0_safe_receiver == null ? null : tmp0_safe_receiver.get_value_j01efc_k$();
  };
  protoOf(AbstractMap).hashCode = function () {
    return hashCode(this.get_entries_p20ztl_k$());
  };
  protoOf(AbstractMap).isEmpty_y1axqb_k$ = function () {
    return this.get_size_woubt6_k$() === 0;
  };
  protoOf(AbstractMap).get_size_woubt6_k$ = function () {
    return this.get_entries_p20ztl_k$().get_size_woubt6_k$();
  };
  protoOf(AbstractMap).toString = function () {
    var tmp = this.get_entries_p20ztl_k$();
    return joinToString_0(tmp, ', ', '{', '}', VOID, VOID, AbstractMap$toString$lambda(this));
  };
  protoOf(AbstractMap).toString_shrnxz_k$ = function (entry) {
    return toString_3(this, entry.get_key_18j28a_k$()) + '=' + toString_3(this, entry.get_value_j01efc_k$());
  };
  protoOf(AbstractMap).get_values_ksazhn_k$ = function () {
    if (this._values_1 == null) {
      var tmp = this;
      tmp._values_1 = new AbstractMap$values$1(this);
    }
    return ensureNotNull(this._values_1);
  };
  function Companion_7() {
  }
  protoOf(Companion_7).unorderedHashCode_9qpwii_k$ = function (c) {
    var hashCode_0 = 0;
    var tmp0_iterator = c.iterator_jk1svi_k$();
    while (tmp0_iterator.hasNext_bitz1p_k$()) {
      var element = tmp0_iterator.next_20eer_k$();
      var tmp = hashCode_0;
      var tmp2_elvis_lhs = element == null ? null : hashCode(element);
      hashCode_0 = tmp + (tmp2_elvis_lhs == null ? 0 : tmp2_elvis_lhs) | 0;
    }
    return hashCode_0;
  };
  protoOf(Companion_7).setEquals_3t788x_k$ = function (c, other) {
    if (!(c.get_size_woubt6_k$() === other.get_size_woubt6_k$()))
      return false;
    // Inline function 'kotlin.collections.containsAll' call
    return c.containsAll_bwkf3g_k$(other);
  };
  var Companion_instance_7;
  function Companion_getInstance_7() {
    return Companion_instance_7;
  }
  function ArrayDeque_init_$Init$($this) {
    AbstractMutableList.call($this);
    ArrayDeque.call($this);
    $this.elementData_1 = Companion_getInstance_8().emptyElementData_1;
    return $this;
  }
  function ArrayDeque_init_$Create$() {
    return ArrayDeque_init_$Init$(objectCreate(protoOf(ArrayDeque)));
  }
  function ensureCapacity_0($this, minCapacity) {
    if (minCapacity < 0)
      throw IllegalStateException_init_$Create$_0('Deque is too big.');
    if (minCapacity <= $this.elementData_1.length)
      return Unit_instance;
    if ($this.elementData_1 === Companion_getInstance_8().emptyElementData_1) {
      var tmp = $this;
      // Inline function 'kotlin.arrayOfNulls' call
      var size = coerceAtLeast(minCapacity, 10);
      tmp.elementData_1 = fillArrayVal(Array(size), null);
      return Unit_instance;
    }
    var newCapacity = Companion_instance_5.newCapacity_jl318a_k$($this.elementData_1.length, minCapacity);
    copyElements($this, newCapacity);
  }
  function copyElements($this, newCapacity) {
    // Inline function 'kotlin.arrayOfNulls' call
    var newElements = fillArrayVal(Array(newCapacity), null);
    // Inline function 'kotlin.collections.copyInto' call
    var this_0 = $this.elementData_1;
    var startIndex = $this.head_1;
    var endIndex = $this.elementData_1.length;
    arrayCopy(this_0, newElements, 0, startIndex, endIndex);
    // Inline function 'kotlin.collections.copyInto' call
    var this_1 = $this.elementData_1;
    var destinationOffset = $this.elementData_1.length - $this.head_1 | 0;
    var endIndex_0 = $this.head_1;
    arrayCopy(this_1, newElements, destinationOffset, 0, endIndex_0);
    $this.head_1 = 0;
    $this.elementData_1 = newElements;
  }
  function positiveMod($this, index) {
    return index >= $this.elementData_1.length ? index - $this.elementData_1.length | 0 : index;
  }
  function incremented($this, index) {
    return index === get_lastIndex_0($this.elementData_1) ? 0 : index + 1 | 0;
  }
  function decremented($this, index) {
    return index === 0 ? get_lastIndex_0($this.elementData_1) : index - 1 | 0;
  }
  function copyCollectionElements($this, internalIndex, elements) {
    var iterator = elements.iterator_jk1svi_k$();
    var inductionVariable = internalIndex;
    var last = $this.elementData_1.length;
    if (inductionVariable < last)
      $l$loop: do {
        var index = inductionVariable;
        inductionVariable = inductionVariable + 1 | 0;
        if (!iterator.hasNext_bitz1p_k$())
          break $l$loop;
        $this.elementData_1[index] = iterator.next_20eer_k$();
      }
       while (inductionVariable < last);
    var inductionVariable_0 = 0;
    var last_0 = $this.head_1;
    if (inductionVariable_0 < last_0)
      $l$loop_0: do {
        var index_0 = inductionVariable_0;
        inductionVariable_0 = inductionVariable_0 + 1 | 0;
        if (!iterator.hasNext_bitz1p_k$())
          break $l$loop_0;
        $this.elementData_1[index_0] = iterator.next_20eer_k$();
      }
       while (inductionVariable_0 < last_0);
    $this.size_1 = $this.size_1 + elements.get_size_woubt6_k$() | 0;
  }
  function Companion_8() {
    Companion_instance_8 = this;
    var tmp = this;
    // Inline function 'kotlin.emptyArray' call
    tmp.emptyElementData_1 = [];
    this.defaultMinCapacity_1 = 10;
  }
  var Companion_instance_8;
  function Companion_getInstance_8() {
    if (Companion_instance_8 == null)
      new Companion_8();
    return Companion_instance_8;
  }
  protoOf(ArrayDeque).get_size_woubt6_k$ = function () {
    return this.size_1;
  };
  protoOf(ArrayDeque).isEmpty_y1axqb_k$ = function () {
    return this.size_1 === 0;
  };
  protoOf(ArrayDeque).addFirst_7io6zl_k$ = function (element) {
    ensureCapacity_0(this, this.size_1 + 1 | 0);
    this.head_1 = decremented(this, this.head_1);
    this.elementData_1[this.head_1] = element;
    this.size_1 = this.size_1 + 1 | 0;
  };
  protoOf(ArrayDeque).addLast_gaaijb_k$ = function (element) {
    ensureCapacity_0(this, this.size_1 + 1 | 0);
    var tmp = this.elementData_1;
    // Inline function 'kotlin.collections.ArrayDeque.internalIndex' call
    var index = this.size_1;
    tmp[positiveMod(this, this.head_1 + index | 0)] = element;
    this.size_1 = this.size_1 + 1 | 0;
  };
  protoOf(ArrayDeque).removeFirst_58pi0k_k$ = function () {
    if (this.isEmpty_y1axqb_k$())
      throw NoSuchElementException_init_$Create$_0('ArrayDeque is empty.');
    // Inline function 'kotlin.collections.ArrayDeque.internalGet' call
    var internalIndex = this.head_1;
    var tmp = this.elementData_1[internalIndex];
    var element = (tmp == null ? true : !(tmp == null)) ? tmp : THROW_CCE();
    this.elementData_1[this.head_1] = null;
    this.head_1 = incremented(this, this.head_1);
    this.size_1 = this.size_1 - 1 | 0;
    return element;
  };
  protoOf(ArrayDeque).removeFirstOrNull_eges3a_k$ = function () {
    return this.isEmpty_y1axqb_k$() ? null : this.removeFirst_58pi0k_k$();
  };
  protoOf(ArrayDeque).removeLast_i5wx8a_k$ = function () {
    if (this.isEmpty_y1axqb_k$())
      throw NoSuchElementException_init_$Create$_0('ArrayDeque is empty.');
    // Inline function 'kotlin.collections.ArrayDeque.internalIndex' call
    var index = get_lastIndex_1(this);
    var internalLastIndex = positiveMod(this, this.head_1 + index | 0);
    // Inline function 'kotlin.collections.ArrayDeque.internalGet' call
    var tmp = this.elementData_1[internalLastIndex];
    var element = (tmp == null ? true : !(tmp == null)) ? tmp : THROW_CCE();
    this.elementData_1[internalLastIndex] = null;
    this.size_1 = this.size_1 - 1 | 0;
    return element;
  };
  protoOf(ArrayDeque).add_utx5q5_k$ = function (element) {
    this.addLast_gaaijb_k$(element);
    return true;
  };
  protoOf(ArrayDeque).add_dl6gt3_k$ = function (index, element) {
    Companion_instance_5.checkPositionIndex_xiph8v_k$(index, this.size_1);
    if (index === this.size_1) {
      this.addLast_gaaijb_k$(element);
      return Unit_instance;
    } else if (index === 0) {
      this.addFirst_7io6zl_k$(element);
      return Unit_instance;
    }
    ensureCapacity_0(this, this.size_1 + 1 | 0);
    // Inline function 'kotlin.collections.ArrayDeque.internalIndex' call
    var internalIndex = positiveMod(this, this.head_1 + index | 0);
    if (index < (this.size_1 + 1 | 0) >> 1) {
      var decrementedInternalIndex = decremented(this, internalIndex);
      var decrementedHead = decremented(this, this.head_1);
      if (decrementedInternalIndex >= this.head_1) {
        this.elementData_1[decrementedHead] = this.elementData_1[this.head_1];
        // Inline function 'kotlin.collections.copyInto' call
        var this_0 = this.elementData_1;
        var destination = this.elementData_1;
        var destinationOffset = this.head_1;
        var startIndex = this.head_1 + 1 | 0;
        var endIndex = decrementedInternalIndex + 1 | 0;
        arrayCopy(this_0, destination, destinationOffset, startIndex, endIndex);
      } else {
        // Inline function 'kotlin.collections.copyInto' call
        var this_1 = this.elementData_1;
        var destination_0 = this.elementData_1;
        var destinationOffset_0 = this.head_1 - 1 | 0;
        var startIndex_0 = this.head_1;
        var endIndex_0 = this.elementData_1.length;
        arrayCopy(this_1, destination_0, destinationOffset_0, startIndex_0, endIndex_0);
        this.elementData_1[this.elementData_1.length - 1 | 0] = this.elementData_1[0];
        // Inline function 'kotlin.collections.copyInto' call
        var this_2 = this.elementData_1;
        var destination_1 = this.elementData_1;
        var endIndex_1 = decrementedInternalIndex + 1 | 0;
        arrayCopy(this_2, destination_1, 0, 1, endIndex_1);
      }
      this.elementData_1[decrementedInternalIndex] = element;
      this.head_1 = decrementedHead;
    } else {
      // Inline function 'kotlin.collections.ArrayDeque.internalIndex' call
      var index_0 = this.size_1;
      var tail = positiveMod(this, this.head_1 + index_0 | 0);
      if (internalIndex < tail) {
        // Inline function 'kotlin.collections.copyInto' call
        var this_3 = this.elementData_1;
        var destination_2 = this.elementData_1;
        var destinationOffset_1 = internalIndex + 1 | 0;
        arrayCopy(this_3, destination_2, destinationOffset_1, internalIndex, tail);
      } else {
        // Inline function 'kotlin.collections.copyInto' call
        var this_4 = this.elementData_1;
        var destination_3 = this.elementData_1;
        arrayCopy(this_4, destination_3, 1, 0, tail);
        this.elementData_1[0] = this.elementData_1[this.elementData_1.length - 1 | 0];
        // Inline function 'kotlin.collections.copyInto' call
        var this_5 = this.elementData_1;
        var destination_4 = this.elementData_1;
        var destinationOffset_2 = internalIndex + 1 | 0;
        var endIndex_2 = this.elementData_1.length - 1 | 0;
        arrayCopy(this_5, destination_4, destinationOffset_2, internalIndex, endIndex_2);
      }
      this.elementData_1[internalIndex] = element;
    }
    this.size_1 = this.size_1 + 1 | 0;
  };
  protoOf(ArrayDeque).addAll_h3ej1q_k$ = function (elements) {
    if (elements.isEmpty_y1axqb_k$())
      return false;
    ensureCapacity_0(this, this.size_1 + elements.get_size_woubt6_k$() | 0);
    // Inline function 'kotlin.collections.ArrayDeque.internalIndex' call
    var index = this.size_1;
    var tmp$ret$0 = positiveMod(this, this.head_1 + index | 0);
    copyCollectionElements(this, tmp$ret$0, elements);
    return true;
  };
  protoOf(ArrayDeque).get_c1px32_k$ = function (index) {
    Companion_instance_5.checkElementIndex_r3t1bm_k$(index, this.size_1);
    // Inline function 'kotlin.collections.ArrayDeque.internalGet' call
    // Inline function 'kotlin.collections.ArrayDeque.internalIndex' call
    var internalIndex = positiveMod(this, this.head_1 + index | 0);
    var tmp = this.elementData_1[internalIndex];
    return (tmp == null ? true : !(tmp == null)) ? tmp : THROW_CCE();
  };
  protoOf(ArrayDeque).set_82063s_k$ = function (index, element) {
    Companion_instance_5.checkElementIndex_r3t1bm_k$(index, this.size_1);
    // Inline function 'kotlin.collections.ArrayDeque.internalIndex' call
    var internalIndex = positiveMod(this, this.head_1 + index | 0);
    // Inline function 'kotlin.collections.ArrayDeque.internalGet' call
    var tmp = this.elementData_1[internalIndex];
    var oldElement = (tmp == null ? true : !(tmp == null)) ? tmp : THROW_CCE();
    this.elementData_1[internalIndex] = element;
    return oldElement;
  };
  protoOf(ArrayDeque).contains_aljjnj_k$ = function (element) {
    return !(this.indexOf_si1fv9_k$(element) === -1);
  };
  protoOf(ArrayDeque).indexOf_si1fv9_k$ = function (element) {
    // Inline function 'kotlin.collections.ArrayDeque.internalIndex' call
    var index = this.size_1;
    var tail = positiveMod(this, this.head_1 + index | 0);
    if (this.head_1 < tail) {
      var inductionVariable = this.head_1;
      if (inductionVariable < tail)
        do {
          var index_0 = inductionVariable;
          inductionVariable = inductionVariable + 1 | 0;
          if (equals(element, this.elementData_1[index_0]))
            return index_0 - this.head_1 | 0;
        }
         while (inductionVariable < tail);
    } else if (this.head_1 >= tail) {
      var inductionVariable_0 = this.head_1;
      var last = this.elementData_1.length;
      if (inductionVariable_0 < last)
        do {
          var index_1 = inductionVariable_0;
          inductionVariable_0 = inductionVariable_0 + 1 | 0;
          if (equals(element, this.elementData_1[index_1]))
            return index_1 - this.head_1 | 0;
        }
         while (inductionVariable_0 < last);
      var inductionVariable_1 = 0;
      if (inductionVariable_1 < tail)
        do {
          var index_2 = inductionVariable_1;
          inductionVariable_1 = inductionVariable_1 + 1 | 0;
          if (equals(element, this.elementData_1[index_2]))
            return (index_2 + this.elementData_1.length | 0) - this.head_1 | 0;
        }
         while (inductionVariable_1 < tail);
    }
    return -1;
  };
  protoOf(ArrayDeque).remove_cedx0m_k$ = function (element) {
    var index = this.indexOf_si1fv9_k$(element);
    if (index === -1)
      return false;
    this.removeAt_6niowx_k$(index);
    return true;
  };
  protoOf(ArrayDeque).removeAt_6niowx_k$ = function (index) {
    Companion_instance_5.checkElementIndex_r3t1bm_k$(index, this.size_1);
    if (index === get_lastIndex_1(this)) {
      return this.removeLast_i5wx8a_k$();
    } else if (index === 0) {
      return this.removeFirst_58pi0k_k$();
    }
    // Inline function 'kotlin.collections.ArrayDeque.internalIndex' call
    var internalIndex = positiveMod(this, this.head_1 + index | 0);
    // Inline function 'kotlin.collections.ArrayDeque.internalGet' call
    var tmp = this.elementData_1[internalIndex];
    var element = (tmp == null ? true : !(tmp == null)) ? tmp : THROW_CCE();
    if (index < this.size_1 >> 1) {
      if (internalIndex >= this.head_1) {
        // Inline function 'kotlin.collections.copyInto' call
        var this_0 = this.elementData_1;
        var destination = this.elementData_1;
        var destinationOffset = this.head_1 + 1 | 0;
        var startIndex = this.head_1;
        arrayCopy(this_0, destination, destinationOffset, startIndex, internalIndex);
      } else {
        // Inline function 'kotlin.collections.copyInto' call
        var this_1 = this.elementData_1;
        var destination_0 = this.elementData_1;
        arrayCopy(this_1, destination_0, 1, 0, internalIndex);
        this.elementData_1[0] = this.elementData_1[this.elementData_1.length - 1 | 0];
        // Inline function 'kotlin.collections.copyInto' call
        var this_2 = this.elementData_1;
        var destination_1 = this.elementData_1;
        var destinationOffset_0 = this.head_1 + 1 | 0;
        var startIndex_0 = this.head_1;
        var endIndex = this.elementData_1.length - 1 | 0;
        arrayCopy(this_2, destination_1, destinationOffset_0, startIndex_0, endIndex);
      }
      this.elementData_1[this.head_1] = null;
      this.head_1 = incremented(this, this.head_1);
    } else {
      // Inline function 'kotlin.collections.ArrayDeque.internalIndex' call
      var index_0 = get_lastIndex_1(this);
      var internalLastIndex = positiveMod(this, this.head_1 + index_0 | 0);
      if (internalIndex <= internalLastIndex) {
        // Inline function 'kotlin.collections.copyInto' call
        var this_3 = this.elementData_1;
        var destination_2 = this.elementData_1;
        var startIndex_1 = internalIndex + 1 | 0;
        var endIndex_0 = internalLastIndex + 1 | 0;
        arrayCopy(this_3, destination_2, internalIndex, startIndex_1, endIndex_0);
      } else {
        // Inline function 'kotlin.collections.copyInto' call
        var this_4 = this.elementData_1;
        var destination_3 = this.elementData_1;
        var startIndex_2 = internalIndex + 1 | 0;
        var endIndex_1 = this.elementData_1.length;
        arrayCopy(this_4, destination_3, internalIndex, startIndex_2, endIndex_1);
        this.elementData_1[this.elementData_1.length - 1 | 0] = this.elementData_1[0];
        // Inline function 'kotlin.collections.copyInto' call
        var this_5 = this.elementData_1;
        var destination_4 = this.elementData_1;
        var endIndex_2 = internalLastIndex + 1 | 0;
        arrayCopy(this_5, destination_4, 0, 1, endIndex_2);
      }
      this.elementData_1[internalLastIndex] = null;
    }
    this.size_1 = this.size_1 - 1 | 0;
    return element;
  };
  protoOf(ArrayDeque).toArray_6cwqme_k$ = function (array) {
    var tmp = array.length >= this.size_1 ? array : arrayOfNulls(array, this.size_1);
    var dest = isArray(tmp) ? tmp : THROW_CCE();
    // Inline function 'kotlin.collections.ArrayDeque.internalIndex' call
    var index = this.size_1;
    var tail = positiveMod(this, this.head_1 + index | 0);
    if (this.head_1 < tail) {
      // Inline function 'kotlin.collections.copyInto' call
      var this_0 = this.elementData_1;
      var startIndex = this.head_1;
      arrayCopy(this_0, dest, 0, startIndex, tail);
    } else {
      // Inline function 'kotlin.collections.isNotEmpty' call
      if (!this.isEmpty_y1axqb_k$()) {
        // Inline function 'kotlin.collections.copyInto' call
        var this_1 = this.elementData_1;
        var startIndex_0 = this.head_1;
        var endIndex = this.elementData_1.length;
        arrayCopy(this_1, dest, 0, startIndex_0, endIndex);
        // Inline function 'kotlin.collections.copyInto' call
        var this_2 = this.elementData_1;
        var destinationOffset = this.elementData_1.length - this.head_1 | 0;
        arrayCopy(this_2, dest, destinationOffset, 0, tail);
      }
    }
    var tmp_0 = terminateCollectionToArray(this.size_1, dest);
    return isArray(tmp_0) ? tmp_0 : THROW_CCE();
  };
  protoOf(ArrayDeque).toArray_jjyjqa_k$ = function () {
    // Inline function 'kotlin.arrayOfNulls' call
    var size = this.size_1;
    var tmp$ret$0 = fillArrayVal(Array(size), null);
    return this.toArray_6cwqme_k$(tmp$ret$0);
  };
  protoOf(ArrayDeque).toArray = function () {
    return this.toArray_jjyjqa_k$();
  };
  function ArrayDeque() {
    Companion_getInstance_8();
    this.head_1 = 0;
    this.size_1 = 0;
  }
  function collectionToArrayCommonImpl(collection) {
    if (collection.isEmpty_y1axqb_k$()) {
      // Inline function 'kotlin.emptyArray' call
      return [];
    }
    // Inline function 'kotlin.arrayOfNulls' call
    var size = collection.get_size_woubt6_k$();
    var destination = fillArrayVal(Array(size), null);
    var iterator = collection.iterator_jk1svi_k$();
    var index = 0;
    while (iterator.hasNext_bitz1p_k$()) {
      var tmp0 = index;
      index = tmp0 + 1 | 0;
      destination[tmp0] = iterator.next_20eer_k$();
    }
    return destination;
  }
  function arrayListOf(elements) {
    return elements.length === 0 ? ArrayList_init_$Create$() : ArrayList_init_$Create$_1(new ArrayAsCollection(elements, true));
  }
  function emptyList() {
    return EmptyList_getInstance();
  }
  function listOf_0(elements) {
    return elements.length > 0 ? asList(elements) : emptyList();
  }
  function get_indices_0(_this__u8e3s4) {
    return numberRangeToNumber(0, _this__u8e3s4.get_size_woubt6_k$() - 1 | 0);
  }
  function get_lastIndex_1(_this__u8e3s4) {
    return _this__u8e3s4.get_size_woubt6_k$() - 1 | 0;
  }
  function EmptyList() {
    EmptyList_instance = this;
    this.serialVersionUID_1 = new Long(-1478467534, -1720727600);
  }
  protoOf(EmptyList).equals = function (other) {
    var tmp;
    if (!(other == null) ? isInterface(other, List) : false) {
      tmp = other.isEmpty_y1axqb_k$();
    } else {
      tmp = false;
    }
    return tmp;
  };
  protoOf(EmptyList).hashCode = function () {
    return 1;
  };
  protoOf(EmptyList).toString = function () {
    return '[]';
  };
  protoOf(EmptyList).get_size_woubt6_k$ = function () {
    return 0;
  };
  protoOf(EmptyList).isEmpty_y1axqb_k$ = function () {
    return true;
  };
  protoOf(EmptyList).contains_a7ux40_k$ = function (element) {
    return false;
  };
  protoOf(EmptyList).contains_aljjnj_k$ = function (element) {
    if (!false)
      return false;
    var tmp;
    if (false) {
      tmp = element;
    } else {
      tmp = THROW_CCE();
    }
    return this.contains_a7ux40_k$(tmp);
  };
  protoOf(EmptyList).containsAll_4yme17_k$ = function (elements) {
    return elements.isEmpty_y1axqb_k$();
  };
  protoOf(EmptyList).containsAll_bwkf3g_k$ = function (elements) {
    return this.containsAll_4yme17_k$(elements);
  };
  protoOf(EmptyList).get_c1px32_k$ = function (index) {
    throw IndexOutOfBoundsException_init_$Create$_0("Empty list doesn't contain element at index " + index + '.');
  };
  protoOf(EmptyList).indexOf_31ms1i_k$ = function (element) {
    return -1;
  };
  protoOf(EmptyList).indexOf_si1fv9_k$ = function (element) {
    if (!false)
      return -1;
    var tmp;
    if (false) {
      tmp = element;
    } else {
      tmp = THROW_CCE();
    }
    return this.indexOf_31ms1i_k$(tmp);
  };
  protoOf(EmptyList).iterator_jk1svi_k$ = function () {
    return EmptyIterator_instance;
  };
  protoOf(EmptyList).listIterator_70e65o_k$ = function (index) {
    if (!(index === 0))
      throw IndexOutOfBoundsException_init_$Create$_0('Index: ' + index);
    return EmptyIterator_instance;
  };
  protoOf(EmptyList).subList_xle3r2_k$ = function (fromIndex, toIndex) {
    if (fromIndex === 0 ? toIndex === 0 : false)
      return this;
    throw IndexOutOfBoundsException_init_$Create$_0('fromIndex: ' + fromIndex + ', toIndex: ' + toIndex);
  };
  var EmptyList_instance;
  function EmptyList_getInstance() {
    if (EmptyList_instance == null)
      new EmptyList();
    return EmptyList_instance;
  }
  function ArrayAsCollection(values, isVarargs) {
    this.values_1 = values;
    this.isVarargs_1 = isVarargs;
  }
  protoOf(ArrayAsCollection).get_size_woubt6_k$ = function () {
    return this.values_1.length;
  };
  protoOf(ArrayAsCollection).isEmpty_y1axqb_k$ = function () {
    // Inline function 'kotlin.collections.isEmpty' call
    return this.values_1.length === 0;
  };
  protoOf(ArrayAsCollection).contains_ccp5tc_k$ = function (element) {
    return contains(this.values_1, element);
  };
  protoOf(ArrayAsCollection).containsAll_bwkfgd_k$ = function (elements) {
    var tmp$ret$0;
    $l$block_0: {
      // Inline function 'kotlin.collections.all' call
      var tmp;
      if (isInterface(elements, Collection)) {
        tmp = elements.isEmpty_y1axqb_k$();
      } else {
        tmp = false;
      }
      if (tmp) {
        tmp$ret$0 = true;
        break $l$block_0;
      }
      var tmp0_iterator = elements.iterator_jk1svi_k$();
      while (tmp0_iterator.hasNext_bitz1p_k$()) {
        var element = tmp0_iterator.next_20eer_k$();
        // Inline function 'kotlin.collections.ArrayAsCollection.containsAll.<anonymous>' call
        if (!this.contains_ccp5tc_k$(element)) {
          tmp$ret$0 = false;
          break $l$block_0;
        }
      }
      tmp$ret$0 = true;
    }
    return tmp$ret$0;
  };
  protoOf(ArrayAsCollection).containsAll_bwkf3g_k$ = function (elements) {
    return this.containsAll_bwkfgd_k$(elements);
  };
  protoOf(ArrayAsCollection).iterator_jk1svi_k$ = function () {
    return arrayIterator(this.values_1);
  };
  function EmptyIterator() {
  }
  protoOf(EmptyIterator).hasNext_bitz1p_k$ = function () {
    return false;
  };
  protoOf(EmptyIterator).hasPrevious_qh0629_k$ = function () {
    return false;
  };
  protoOf(EmptyIterator).nextIndex_jshxun_k$ = function () {
    return 0;
  };
  protoOf(EmptyIterator).next_20eer_k$ = function () {
    throw NoSuchElementException_init_$Create$();
  };
  protoOf(EmptyIterator).previous_l2dfd5_k$ = function () {
    throw NoSuchElementException_init_$Create$();
  };
  var EmptyIterator_instance;
  function EmptyIterator_getInstance() {
    return EmptyIterator_instance;
  }
  function optimizeReadOnlyList(_this__u8e3s4) {
    switch (_this__u8e3s4.get_size_woubt6_k$()) {
      case 0:
        return emptyList();
      case 1:
        return listOf(_this__u8e3s4.get_c1px32_k$(0));
      default:
        return _this__u8e3s4;
    }
  }
  function throwCountOverflow() {
    throw ArithmeticException_init_$Create$_0('Count overflow has happened.');
  }
  function throwIndexOverflow() {
    throw ArithmeticException_init_$Create$_0('Index overflow has happened.');
  }
  function asCollection(_this__u8e3s4) {
    return new ArrayAsCollection(_this__u8e3s4, false);
  }
  function collectionSizeOrDefault(_this__u8e3s4, default_0) {
    var tmp;
    if (isInterface(_this__u8e3s4, Collection)) {
      tmp = _this__u8e3s4.get_size_woubt6_k$();
    } else {
      tmp = default_0;
    }
    return tmp;
  }
  function getOrImplicitDefault(_this__u8e3s4, key) {
    if (isInterface(_this__u8e3s4, MapWithDefault))
      return _this__u8e3s4.getOrImplicitDefault_figf1n_k$(key);
    var tmp$ret$0;
    $l$block: {
      // Inline function 'kotlin.collections.getOrElseNullable' call
      var value = _this__u8e3s4.get_wei43m_k$(key);
      if (value == null ? !_this__u8e3s4.containsKey_aw81wo_k$(key) : false) {
        throw NoSuchElementException_init_$Create$_0('Key ' + key + ' is missing in the map.');
      } else {
        tmp$ret$0 = (value == null ? true : !(value == null)) ? value : THROW_CCE();
        break $l$block;
      }
    }
    return tmp$ret$0;
  }
  function MapWithDefault() {
  }
  function mapOf_0(pairs) {
    return pairs.length > 0 ? toMap_0(pairs, LinkedHashMap_init_$Create$_0(mapCapacity(pairs.length))) : emptyMap();
  }
  function toMap(_this__u8e3s4) {
    if (isInterface(_this__u8e3s4, Collection)) {
      var tmp;
      switch (_this__u8e3s4.get_size_woubt6_k$()) {
        case 0:
          tmp = emptyMap();
          break;
        case 1:
          var tmp_0;
          if (isInterface(_this__u8e3s4, List)) {
            tmp_0 = _this__u8e3s4.get_c1px32_k$(0);
          } else {
            tmp_0 = _this__u8e3s4.iterator_jk1svi_k$().next_20eer_k$();
          }

          tmp = mapOf(tmp_0);
          break;
        default:
          tmp = toMap_1(_this__u8e3s4, LinkedHashMap_init_$Create$_0(mapCapacity(_this__u8e3s4.get_size_woubt6_k$())));
          break;
      }
      return tmp;
    }
    return optimizeReadOnlyMap(toMap_1(_this__u8e3s4, LinkedHashMap_init_$Create$()));
  }
  function getValue(_this__u8e3s4, key) {
    return getOrImplicitDefault(_this__u8e3s4, key);
  }
  function emptyMap() {
    var tmp = EmptyMap_getInstance();
    return isInterface(tmp, Map_0) ? tmp : THROW_CCE();
  }
  function toMap_0(_this__u8e3s4, destination) {
    // Inline function 'kotlin.apply' call
    // Inline function 'kotlin.contracts.contract' call
    // Inline function 'kotlin.collections.toMap.<anonymous>' call
    putAll(destination, _this__u8e3s4);
    return destination;
  }
  function toMap_1(_this__u8e3s4, destination) {
    // Inline function 'kotlin.apply' call
    // Inline function 'kotlin.contracts.contract' call
    // Inline function 'kotlin.collections.toMap.<anonymous>' call
    putAll_0(destination, _this__u8e3s4);
    return destination;
  }
  function optimizeReadOnlyMap(_this__u8e3s4) {
    var tmp;
    switch (_this__u8e3s4.get_size_woubt6_k$()) {
      case 0:
        tmp = emptyMap();
        break;
      case 1:
        // Inline function 'kotlin.collections.toSingletonMapOrSelf' call

        tmp = _this__u8e3s4;
        break;
      default:
        tmp = _this__u8e3s4;
        break;
    }
    return tmp;
  }
  function EmptyMap() {
    EmptyMap_instance = this;
    this.serialVersionUID_1 = new Long(-888910638, 1920087921);
  }
  protoOf(EmptyMap).equals = function (other) {
    var tmp;
    if (!(other == null) ? isInterface(other, Map_0) : false) {
      tmp = other.isEmpty_y1axqb_k$();
    } else {
      tmp = false;
    }
    return tmp;
  };
  protoOf(EmptyMap).hashCode = function () {
    return 0;
  };
  protoOf(EmptyMap).toString = function () {
    return '{}';
  };
  protoOf(EmptyMap).get_size_woubt6_k$ = function () {
    return 0;
  };
  protoOf(EmptyMap).isEmpty_y1axqb_k$ = function () {
    return true;
  };
  protoOf(EmptyMap).containsKey_v2r3nj_k$ = function (key) {
    return false;
  };
  protoOf(EmptyMap).containsKey_aw81wo_k$ = function (key) {
    if (!(key == null ? true : !(key == null)))
      return false;
    return this.containsKey_v2r3nj_k$((key == null ? true : !(key == null)) ? key : THROW_CCE());
  };
  protoOf(EmptyMap).get_eccq09_k$ = function (key) {
    return null;
  };
  protoOf(EmptyMap).get_wei43m_k$ = function (key) {
    if (!(key == null ? true : !(key == null)))
      return null;
    return this.get_eccq09_k$((key == null ? true : !(key == null)) ? key : THROW_CCE());
  };
  protoOf(EmptyMap).get_entries_p20ztl_k$ = function () {
    return EmptySet_getInstance();
  };
  protoOf(EmptyMap).get_values_ksazhn_k$ = function () {
    return EmptyList_getInstance();
  };
  var EmptyMap_instance;
  function EmptyMap_getInstance() {
    if (EmptyMap_instance == null)
      new EmptyMap();
    return EmptyMap_instance;
  }
  function putAll(_this__u8e3s4, pairs) {
    var inductionVariable = 0;
    var last = pairs.length;
    while (inductionVariable < last) {
      var tmp1_loop_parameter = pairs[inductionVariable];
      inductionVariable = inductionVariable + 1 | 0;
      var key = tmp1_loop_parameter.component1_7eebsc_k$();
      var value = tmp1_loop_parameter.component2_7eebsb_k$();
      _this__u8e3s4.put_4fpzoq_k$(key, value);
    }
  }
  function putAll_0(_this__u8e3s4, pairs) {
    var tmp0_iterator = pairs.iterator_jk1svi_k$();
    while (tmp0_iterator.hasNext_bitz1p_k$()) {
      var tmp1_loop_parameter = tmp0_iterator.next_20eer_k$();
      var key = tmp1_loop_parameter.component1_7eebsc_k$();
      var value = tmp1_loop_parameter.component2_7eebsb_k$();
      _this__u8e3s4.put_4fpzoq_k$(key, value);
    }
  }
  function hashMapOf(pairs) {
    // Inline function 'kotlin.apply' call
    var this_0 = HashMap_init_$Create$_0(mapCapacity(pairs.length));
    // Inline function 'kotlin.contracts.contract' call
    // Inline function 'kotlin.collections.hashMapOf.<anonymous>' call
    putAll(this_0, pairs);
    return this_0;
  }
  function removeAll(_this__u8e3s4, predicate) {
    return filterInPlace(_this__u8e3s4, predicate, true);
  }
  function addAll(_this__u8e3s4, elements) {
    if (isInterface(elements, Collection))
      return _this__u8e3s4.addAll_h3ej1q_k$(elements);
    else {
      var result = false;
      var tmp1_iterator = elements.iterator_jk1svi_k$();
      while (tmp1_iterator.hasNext_bitz1p_k$()) {
        var item = tmp1_iterator.next_20eer_k$();
        if (_this__u8e3s4.add_utx5q5_k$(item))
          result = true;
      }
      return result;
    }
  }
  function filterInPlace(_this__u8e3s4, predicate, predicateResultToRemove) {
    if (!isInterface(_this__u8e3s4, RandomAccess)) {
      return filterInPlace_0(isInterface(_this__u8e3s4, MutableIterable) ? _this__u8e3s4 : THROW_CCE(), predicate, predicateResultToRemove);
    }
    var writeIndex = 0;
    var inductionVariable = 0;
    var last = get_lastIndex_1(_this__u8e3s4);
    if (inductionVariable <= last)
      $l$loop: do {
        var readIndex = inductionVariable;
        inductionVariable = inductionVariable + 1 | 0;
        var element = _this__u8e3s4.get_c1px32_k$(readIndex);
        if (predicate(element) === predicateResultToRemove)
          continue $l$loop;
        if (!(writeIndex === readIndex)) {
          _this__u8e3s4.set_82063s_k$(writeIndex, element);
        }
        writeIndex = writeIndex + 1 | 0;
      }
       while (!(readIndex === last));
    if (writeIndex < _this__u8e3s4.get_size_woubt6_k$()) {
      var inductionVariable_0 = get_lastIndex_1(_this__u8e3s4);
      var last_0 = writeIndex;
      if (last_0 <= inductionVariable_0)
        do {
          var removeIndex = inductionVariable_0;
          inductionVariable_0 = inductionVariable_0 + -1 | 0;
          _this__u8e3s4.removeAt_6niowx_k$(removeIndex);
        }
         while (!(removeIndex === last_0));
      return true;
    } else {
      return false;
    }
  }
  function filterInPlace_0(_this__u8e3s4, predicate, predicateResultToRemove) {
    var result = false;
    // Inline function 'kotlin.with' call
    // Inline function 'kotlin.contracts.contract' call
    var $this$with = _this__u8e3s4.iterator_jk1svi_k$();
    while ($this$with.hasNext_bitz1p_k$())
      if (predicate($this$with.next_20eer_k$()) === predicateResultToRemove) {
        $this$with.remove_ldkf9o_k$();
        result = true;
      }
    return result;
  }
  function IntIterator() {
  }
  protoOf(IntIterator).next_20eer_k$ = function () {
    return this.nextInt_ujorgc_k$();
  };
  function generateSequence(seed, nextFunction) {
    var tmp;
    if (seed == null) {
      tmp = EmptySequence_instance;
    } else {
      tmp = new GeneratorSequence(generateSequence$lambda(seed), nextFunction);
    }
    return tmp;
  }
  function TransformingSequence$iterator$1(this$0) {
    this.this$0__1 = this$0;
    this.iterator_1 = this$0.sequence_1.iterator_jk1svi_k$();
  }
  protoOf(TransformingSequence$iterator$1).next_20eer_k$ = function () {
    return this.this$0__1.transformer_1(this.iterator_1.next_20eer_k$());
  };
  protoOf(TransformingSequence$iterator$1).hasNext_bitz1p_k$ = function () {
    return this.iterator_1.hasNext_bitz1p_k$();
  };
  function TransformingSequence(sequence, transformer) {
    this.sequence_1 = sequence;
    this.transformer_1 = transformer;
  }
  protoOf(TransformingSequence).iterator_jk1svi_k$ = function () {
    return new TransformingSequence$iterator$1(this);
  };
  function calcNext($this) {
    if ($this.iterator_1.hasNext_bitz1p_k$()) {
      var item = $this.iterator_1.next_20eer_k$();
      if ($this.this$0__1.predicate_1(item)) {
        $this.nextState_1 = 1;
        $this.nextItem_1 = item;
        return Unit_instance;
      }
    }
    $this.nextState_1 = 0;
  }
  function TakeWhileSequence$iterator$1(this$0) {
    this.this$0__1 = this$0;
    this.iterator_1 = this$0.sequence_1.iterator_jk1svi_k$();
    this.nextState_1 = -1;
    this.nextItem_1 = null;
  }
  protoOf(TakeWhileSequence$iterator$1).next_20eer_k$ = function () {
    if (this.nextState_1 === -1) {
      calcNext(this);
    }
    if (this.nextState_1 === 0)
      throw NoSuchElementException_init_$Create$();
    var tmp = this.nextItem_1;
    var result = (tmp == null ? true : !(tmp == null)) ? tmp : THROW_CCE();
    this.nextItem_1 = null;
    this.nextState_1 = -1;
    return result;
  };
  protoOf(TakeWhileSequence$iterator$1).hasNext_bitz1p_k$ = function () {
    if (this.nextState_1 === -1) {
      calcNext(this);
    }
    return this.nextState_1 === 1;
  };
  function TakeWhileSequence(sequence, predicate) {
    this.sequence_1 = sequence;
    this.predicate_1 = predicate;
  }
  protoOf(TakeWhileSequence).iterator_jk1svi_k$ = function () {
    return new TakeWhileSequence$iterator$1(this);
  };
  function EmptySequence() {
  }
  protoOf(EmptySequence).iterator_jk1svi_k$ = function () {
    return EmptyIterator_instance;
  };
  var EmptySequence_instance;
  function EmptySequence_getInstance() {
    return EmptySequence_instance;
  }
  function calcNext_0($this) {
    $this.nextItem_1 = $this.nextState_1 === -2 ? $this.this$0__1.getInitialValue_1() : $this.this$0__1.getNextValue_1(ensureNotNull($this.nextItem_1));
    $this.nextState_1 = $this.nextItem_1 == null ? 0 : 1;
  }
  function GeneratorSequence$iterator$1(this$0) {
    this.this$0__1 = this$0;
    this.nextItem_1 = null;
    this.nextState_1 = -2;
  }
  protoOf(GeneratorSequence$iterator$1).next_20eer_k$ = function () {
    if (this.nextState_1 < 0) {
      calcNext_0(this);
    }
    if (this.nextState_1 === 0)
      throw NoSuchElementException_init_$Create$();
    var tmp = this.nextItem_1;
    var result = !(tmp == null) ? tmp : THROW_CCE();
    this.nextState_1 = -1;
    return result;
  };
  protoOf(GeneratorSequence$iterator$1).hasNext_bitz1p_k$ = function () {
    if (this.nextState_1 < 0) {
      calcNext_0(this);
    }
    return this.nextState_1 === 1;
  };
  function GeneratorSequence(getInitialValue, getNextValue) {
    this.getInitialValue_1 = getInitialValue;
    this.getNextValue_1 = getNextValue;
  }
  protoOf(GeneratorSequence).iterator_jk1svi_k$ = function () {
    return new GeneratorSequence$iterator$1(this);
  };
  function generateSequence$lambda($seed) {
    return function () {
      return $seed;
    };
  }
  function EmptySet() {
    EmptySet_instance = this;
    this.serialVersionUID_1 = new Long(1993859828, 793161749);
  }
  protoOf(EmptySet).equals = function (other) {
    var tmp;
    if (!(other == null) ? isInterface(other, Set) : false) {
      tmp = other.isEmpty_y1axqb_k$();
    } else {
      tmp = false;
    }
    return tmp;
  };
  protoOf(EmptySet).hashCode = function () {
    return 0;
  };
  protoOf(EmptySet).toString = function () {
    return '[]';
  };
  protoOf(EmptySet).get_size_woubt6_k$ = function () {
    return 0;
  };
  protoOf(EmptySet).isEmpty_y1axqb_k$ = function () {
    return true;
  };
  protoOf(EmptySet).contains_a7ux40_k$ = function (element) {
    return false;
  };
  protoOf(EmptySet).contains_aljjnj_k$ = function (element) {
    if (!false)
      return false;
    var tmp;
    if (false) {
      tmp = element;
    } else {
      tmp = THROW_CCE();
    }
    return this.contains_a7ux40_k$(tmp);
  };
  protoOf(EmptySet).containsAll_4yme17_k$ = function (elements) {
    return elements.isEmpty_y1axqb_k$();
  };
  protoOf(EmptySet).containsAll_bwkf3g_k$ = function (elements) {
    return this.containsAll_4yme17_k$(elements);
  };
  protoOf(EmptySet).iterator_jk1svi_k$ = function () {
    return EmptyIterator_instance;
  };
  var EmptySet_instance;
  function EmptySet_getInstance() {
    if (EmptySet_instance == null)
      new EmptySet();
    return EmptySet_instance;
  }
  function emptySet() {
    return EmptySet_getInstance();
  }
  function optimizeReadOnlySet(_this__u8e3s4) {
    switch (_this__u8e3s4.get_size_woubt6_k$()) {
      case 0:
        return emptySet();
      case 1:
        return setOf(_this__u8e3s4.iterator_jk1svi_k$().next_20eer_k$());
      default:
        return _this__u8e3s4;
    }
  }
  function hashSetOf(elements) {
    return toCollection(elements, HashSet_init_$Create$_0(mapCapacity(elements.length)));
  }
  function naturalOrder() {
    var tmp = NaturalOrderComparator_instance;
    return isInterface(tmp, Comparator) ? tmp : THROW_CCE();
  }
  function NaturalOrderComparator() {
  }
  protoOf(NaturalOrderComparator).compare_ftmrut_k$ = function (a, b) {
    return compareTo(a, b);
  };
  protoOf(NaturalOrderComparator).compare = function (a, b) {
    var tmp = (!(a == null) ? isComparable(a) : false) ? a : THROW_CCE();
    return this.compare_ftmrut_k$(tmp, (!(b == null) ? isComparable(b) : false) ? b : THROW_CCE());
  };
  var NaturalOrderComparator_instance;
  function NaturalOrderComparator_getInstance() {
    return NaturalOrderComparator_instance;
  }
  function compareValues(a, b) {
    if (a === b)
      return 0;
    if (a == null)
      return -1;
    if (b == null)
      return 1;
    return compareTo((!(a == null) ? isComparable(a) : false) ? a : THROW_CCE(), b);
  }
  function getProgressionLastElement(start, end, step) {
    var tmp;
    if (step > 0) {
      tmp = start >= end ? end : end - differenceModulo(end, start, step) | 0;
    } else if (step < 0) {
      tmp = start <= end ? end : end + differenceModulo(start, end, -step | 0) | 0;
    } else {
      throw IllegalArgumentException_init_$Create$_0('Step is zero.');
    }
    return tmp;
  }
  function differenceModulo(a, b, c) {
    return mod(mod(a, c) - mod(b, c) | 0, c);
  }
  function mod(a, b) {
    var mod = a % b | 0;
    return mod >= 0 ? mod : mod + b | 0;
  }
  function Default() {
    Default_instance = this;
    Random.call(this);
    this.defaultRandom_1 = defaultPlatformRandom();
  }
  protoOf(Default).nextBits_kty4bl_k$ = function (bitCount) {
    return this.defaultRandom_1.nextBits_kty4bl_k$(bitCount);
  };
  protoOf(Default).nextInt_ujorgc_k$ = function () {
    return this.defaultRandom_1.nextInt_ujorgc_k$();
  };
  protoOf(Default).nextInt_kn2qxo_k$ = function (until) {
    return this.defaultRandom_1.nextInt_kn2qxo_k$(until);
  };
  protoOf(Default).nextInt_ak696k_k$ = function (from, until) {
    return this.defaultRandom_1.nextInt_ak696k_k$(from, until);
  };
  protoOf(Default).nextBoolean_nfdk1h_k$ = function () {
    return this.defaultRandom_1.nextBoolean_nfdk1h_k$();
  };
  protoOf(Default).nextDouble_s2xvfg_k$ = function () {
    return this.defaultRandom_1.nextDouble_s2xvfg_k$();
  };
  var Default_instance;
  function Default_getInstance() {
    if (Default_instance == null)
      new Default();
    return Default_instance;
  }
  function Random() {
    Default_getInstance();
  }
  protoOf(Random).nextInt_ujorgc_k$ = function () {
    return this.nextBits_kty4bl_k$(32);
  };
  protoOf(Random).nextInt_kn2qxo_k$ = function (until) {
    return this.nextInt_ak696k_k$(0, until);
  };
  protoOf(Random).nextInt_ak696k_k$ = function (from, until) {
    checkRangeBounds(from, until);
    var n = until - from | 0;
    if (n > 0 ? true : n === IntCompanionObject_instance.MIN_VALUE) {
      var tmp;
      if ((n & (-n | 0)) === n) {
        var bitCount = fastLog2(n);
        tmp = this.nextBits_kty4bl_k$(bitCount);
      } else {
        var v;
        do {
          var bits = this.nextInt_ujorgc_k$() >>> 1 | 0;
          v = bits % n | 0;
        }
         while (((bits - v | 0) + (n - 1 | 0) | 0) < 0);
        tmp = v;
      }
      var rnd = tmp;
      return from + rnd | 0;
    } else {
      while (true) {
        var rnd_0 = this.nextInt_ujorgc_k$();
        if (from <= rnd_0 ? rnd_0 < until : false)
          return rnd_0;
      }
    }
  };
  protoOf(Random).nextBoolean_nfdk1h_k$ = function () {
    return !(this.nextBits_kty4bl_k$(1) === 0);
  };
  protoOf(Random).nextDouble_s2xvfg_k$ = function () {
    return doubleFromParts(this.nextBits_kty4bl_k$(26), this.nextBits_kty4bl_k$(27));
  };
  function Random_0(seed) {
    return XorWowRandom_init_$Create$(seed, seed >> 31);
  }
  function checkRangeBounds(from, until) {
    // Inline function 'kotlin.contracts.contract' call
    var tmp;
    if (!(until > from)) {
      // Inline function 'kotlin.random.checkRangeBounds.<anonymous>' call
      var message = boundsErrorMessage(from, until);
      throw IllegalArgumentException_init_$Create$_0(toString_1(message));
    }
    return tmp;
  }
  function fastLog2(value) {
    // Inline function 'kotlin.countLeadingZeroBits' call
    return 31 - clz32(value) | 0;
  }
  function boundsErrorMessage(from, until) {
    return 'Random range is empty: [' + toString_1(from) + ', ' + toString_1(until) + ').';
  }
  function takeUpperBits(_this__u8e3s4, bitCount) {
    return (_this__u8e3s4 >>> (32 - bitCount | 0) | 0) & (-bitCount | 0) >> 31;
  }
  function XorWowRandom_init_$Init$(seed1, seed2, $this) {
    XorWowRandom.call($this, seed1, seed2, 0, 0, ~seed1, seed1 << 10 ^ (seed2 >>> 4 | 0));
    return $this;
  }
  function XorWowRandom_init_$Create$(seed1, seed2) {
    return XorWowRandom_init_$Init$(seed1, seed2, objectCreate(protoOf(XorWowRandom)));
  }
  function Companion_9() {
    Companion_instance_9 = this;
    this.serialVersionUID_1 = new Long(0, 0);
  }
  var Companion_instance_9;
  function Companion_getInstance_9() {
    if (Companion_instance_9 == null)
      new Companion_9();
    return Companion_instance_9;
  }
  function XorWowRandom(x, y, z, w, v, addend) {
    Companion_getInstance_9();
    Random.call(this);
    this.x_1 = x;
    this.y_1 = y;
    this.z_1 = z;
    this.w_1 = w;
    this.v_1 = v;
    this.addend_1 = addend;
    // Inline function 'kotlin.require' call
    // Inline function 'kotlin.contracts.contract' call
    if (!!((this.x_1 | this.y_1 | this.z_1 | this.w_1 | this.v_1) === 0)) {
      // Inline function 'kotlin.random.XorWowRandom.<anonymous>' call
      var message = 'Initial state must have at least one non-zero element.';
      throw IllegalArgumentException_init_$Create$_0(toString_1(message));
    }
    // Inline function 'kotlin.repeat' call
    // Inline function 'kotlin.contracts.contract' call
    var inductionVariable = 0;
    if (inductionVariable < 64)
      do {
        var index = inductionVariable;
        inductionVariable = inductionVariable + 1 | 0;
        // Inline function 'kotlin.random.XorWowRandom.<anonymous>' call
        this.nextInt_ujorgc_k$();
      }
       while (inductionVariable < 64);
  }
  protoOf(XorWowRandom).nextInt_ujorgc_k$ = function () {
    var t = this.x_1;
    t = t ^ (t >>> 2 | 0);
    this.x_1 = this.y_1;
    this.y_1 = this.z_1;
    this.z_1 = this.w_1;
    var v0 = this.v_1;
    this.w_1 = v0;
    t = t ^ t << 1 ^ v0 ^ v0 << 4;
    this.v_1 = t;
    this.addend_1 = this.addend_1 + 362437 | 0;
    return t + this.addend_1 | 0;
  };
  protoOf(XorWowRandom).nextBits_kty4bl_k$ = function (bitCount) {
    return takeUpperBits(this.nextInt_ujorgc_k$(), bitCount);
  };
  function Companion_10() {
    Companion_instance_10 = this;
    this.EMPTY_1 = new IntRange(1, 0);
  }
  var Companion_instance_10;
  function Companion_getInstance_10() {
    if (Companion_instance_10 == null)
      new Companion_10();
    return Companion_instance_10;
  }
  function IntRange(start, endInclusive) {
    Companion_getInstance_10();
    IntProgression.call(this, start, endInclusive, 1);
  }
  protoOf(IntRange).get_start_iypx6h_k$ = function () {
    return this.first_1;
  };
  protoOf(IntRange).get_endInclusive_r07xpi_k$ = function () {
    return this.last_1;
  };
  protoOf(IntRange).isEmpty_y1axqb_k$ = function () {
    return this.first_1 > this.last_1;
  };
  protoOf(IntRange).equals = function (other) {
    var tmp;
    if (other instanceof IntRange) {
      tmp = (this.isEmpty_y1axqb_k$() ? other.isEmpty_y1axqb_k$() : false) ? true : this.first_1 === other.first_1 ? this.last_1 === other.last_1 : false;
    } else {
      tmp = false;
    }
    return tmp;
  };
  protoOf(IntRange).hashCode = function () {
    return this.isEmpty_y1axqb_k$() ? -1 : imul(31, this.first_1) + this.last_1 | 0;
  };
  protoOf(IntRange).toString = function () {
    return '' + this.first_1 + '..' + this.last_1;
  };
  function IntProgressionIterator(first, last, step) {
    IntIterator.call(this);
    this.step_1 = step;
    this.finalElement_1 = last;
    this.hasNext_1 = this.step_1 > 0 ? first <= last : first >= last;
    this.next_1 = this.hasNext_1 ? first : this.finalElement_1;
  }
  protoOf(IntProgressionIterator).hasNext_bitz1p_k$ = function () {
    return this.hasNext_1;
  };
  protoOf(IntProgressionIterator).nextInt_ujorgc_k$ = function () {
    var value = this.next_1;
    if (value === this.finalElement_1) {
      if (!this.hasNext_1)
        throw NoSuchElementException_init_$Create$();
      this.hasNext_1 = false;
    } else {
      this.next_1 = this.next_1 + this.step_1 | 0;
    }
    return value;
  };
  function Companion_11() {
  }
  protoOf(Companion_11).fromClosedRange_y6bqsv_k$ = function (rangeStart, rangeEnd, step) {
    return new IntProgression(rangeStart, rangeEnd, step);
  };
  var Companion_instance_11;
  function Companion_getInstance_11() {
    return Companion_instance_11;
  }
  function IntProgression(start, endInclusive, step) {
    if (step === 0)
      throw IllegalArgumentException_init_$Create$_0('Step must be non-zero.');
    if (step === IntCompanionObject_instance.MIN_VALUE)
      throw IllegalArgumentException_init_$Create$_0('Step must be greater than Int.MIN_VALUE to avoid overflow on negation.');
    this.first_1 = start;
    this.last_1 = getProgressionLastElement(start, endInclusive, step);
    this.step_1 = step;
  }
  protoOf(IntProgression).iterator_jk1svi_k$ = function () {
    return new IntProgressionIterator(this.first_1, this.last_1, this.step_1);
  };
  protoOf(IntProgression).isEmpty_y1axqb_k$ = function () {
    return this.step_1 > 0 ? this.first_1 > this.last_1 : this.first_1 < this.last_1;
  };
  protoOf(IntProgression).equals = function (other) {
    var tmp;
    if (other instanceof IntProgression) {
      tmp = (this.isEmpty_y1axqb_k$() ? other.isEmpty_y1axqb_k$() : false) ? true : (this.first_1 === other.first_1 ? this.last_1 === other.last_1 : false) ? this.step_1 === other.step_1 : false;
    } else {
      tmp = false;
    }
    return tmp;
  };
  protoOf(IntProgression).hashCode = function () {
    return this.isEmpty_y1axqb_k$() ? -1 : imul(31, imul(31, this.first_1) + this.last_1 | 0) + this.step_1 | 0;
  };
  protoOf(IntProgression).toString = function () {
    return this.step_1 > 0 ? '' + this.first_1 + '..' + this.last_1 + ' step ' + this.step_1 : '' + this.first_1 + ' downTo ' + this.last_1 + ' step ' + (-this.step_1 | 0);
  };
  function checkStepIsPositive(isPositive, step) {
    if (!isPositive)
      throw IllegalArgumentException_init_$Create$_0('Step must be positive, was: ' + toString_1(step) + '.');
  }
  function appendElement(_this__u8e3s4, element, transform) {
    if (!(transform == null)) {
      _this__u8e3s4.append_jgojdo_k$(transform(element));
    } else {
      if (element == null ? true : isCharSequence(element)) {
        _this__u8e3s4.append_jgojdo_k$(element);
      } else {
        if (element instanceof Char) {
          _this__u8e3s4.append_58al37_k$(element.value_1);
        } else {
          _this__u8e3s4.append_jgojdo_k$(toString_0(element));
        }
      }
    }
  }
  function equals_0(_this__u8e3s4, other, ignoreCase) {
    ignoreCase = ignoreCase === VOID ? false : ignoreCase;
    if (_this__u8e3s4 === other)
      return true;
    if (!ignoreCase)
      return false;
    var thisUpper = uppercaseChar(_this__u8e3s4);
    var otherUpper = uppercaseChar(other);
    var tmp;
    if (thisUpper === otherUpper) {
      tmp = true;
    } else {
      // Inline function 'kotlin.text.lowercaseChar' call
      // Inline function 'kotlin.text.lowercase' call
      // Inline function 'kotlin.js.unsafeCast' call
      // Inline function 'kotlin.js.asDynamic' call
      var tmp$ret$2 = toString(thisUpper).toLowerCase();
      var tmp_0 = charSequenceGet(tmp$ret$2, 0);
      // Inline function 'kotlin.text.lowercaseChar' call
      // Inline function 'kotlin.text.lowercase' call
      // Inline function 'kotlin.js.unsafeCast' call
      // Inline function 'kotlin.js.asDynamic' call
      var tmp$ret$6 = toString(otherUpper).toLowerCase();
      tmp = tmp_0 === charSequenceGet(tmp$ret$6, 0);
    }
    return tmp;
  }
  function toIntOrNull(_this__u8e3s4) {
    return toIntOrNull_0(_this__u8e3s4, 10);
  }
  function numberFormatError(input) {
    throw NumberFormatException_init_$Create$_0("Invalid number format: '" + input + "'");
  }
  function toIntOrNull_0(_this__u8e3s4, radix) {
    checkRadix(radix);
    var length = _this__u8e3s4.length;
    if (length === 0)
      return null;
    var start;
    var isNegative;
    var limit;
    var firstChar = charSequenceGet(_this__u8e3s4, 0);
    if (Char__compareTo_impl_ypi4mb(firstChar, _Char___init__impl__6a9atx(48)) < 0) {
      if (length === 1)
        return null;
      start = 1;
      if (firstChar === _Char___init__impl__6a9atx(45)) {
        isNegative = true;
        limit = IntCompanionObject_instance.MIN_VALUE;
      } else if (firstChar === _Char___init__impl__6a9atx(43)) {
        isNegative = false;
        limit = -IntCompanionObject_instance.MAX_VALUE | 0;
      } else
        return null;
    } else {
      start = 0;
      isNegative = false;
      limit = -IntCompanionObject_instance.MAX_VALUE | 0;
    }
    var limitForMaxRadix = (-IntCompanionObject_instance.MAX_VALUE | 0) / 36 | 0;
    var limitBeforeMul = limitForMaxRadix;
    var result = 0;
    var inductionVariable = start;
    if (inductionVariable < length)
      do {
        var i = inductionVariable;
        inductionVariable = inductionVariable + 1 | 0;
        var digit = digitOf(charSequenceGet(_this__u8e3s4, i), radix);
        if (digit < 0)
          return null;
        if (result < limitBeforeMul) {
          if (limitBeforeMul === limitForMaxRadix) {
            limitBeforeMul = limit / radix | 0;
            if (result < limitBeforeMul) {
              return null;
            }
          } else {
            return null;
          }
        }
        result = imul(result, radix);
        if (result < (limit + digit | 0))
          return null;
        result = result - digit | 0;
      }
       while (inductionVariable < length);
    return isNegative ? result : -result | 0;
  }
  function get_lastIndex_2(_this__u8e3s4) {
    return charSequenceLength(_this__u8e3s4) - 1 | 0;
  }
  function split(_this__u8e3s4, delimiters, ignoreCase, limit) {
    ignoreCase = ignoreCase === VOID ? false : ignoreCase;
    limit = limit === VOID ? 0 : limit;
    if (delimiters.length === 1) {
      return split_0(_this__u8e3s4, toString(delimiters[0]), ignoreCase, limit);
    }
    // Inline function 'kotlin.collections.map' call
    var this_0 = asIterable(rangesDelimitedBy(_this__u8e3s4, delimiters, VOID, ignoreCase, limit));
    // Inline function 'kotlin.collections.mapTo' call
    var destination = ArrayList_init_$Create$_0(collectionSizeOrDefault(this_0, 10));
    var tmp0_iterator = this_0.iterator_jk1svi_k$();
    while (tmp0_iterator.hasNext_bitz1p_k$()) {
      var item = tmp0_iterator.next_20eer_k$();
      // Inline function 'kotlin.text.split.<anonymous>' call
      var tmp$ret$0 = substring(_this__u8e3s4, item);
      destination.add_utx5q5_k$(tmp$ret$0);
    }
    return destination;
  }
  function indexOf_1(_this__u8e3s4, string, startIndex, ignoreCase) {
    startIndex = startIndex === VOID ? 0 : startIndex;
    ignoreCase = ignoreCase === VOID ? false : ignoreCase;
    var tmp;
    var tmp_0;
    if (ignoreCase) {
      tmp_0 = true;
    } else {
      tmp_0 = !(typeof _this__u8e3s4 === 'string');
    }
    if (tmp_0) {
      tmp = indexOf_3(_this__u8e3s4, string, startIndex, charSequenceLength(_this__u8e3s4), ignoreCase);
    } else {
      // Inline function 'kotlin.text.nativeIndexOf' call
      // Inline function 'kotlin.js.asDynamic' call
      tmp = _this__u8e3s4.indexOf(string, startIndex);
    }
    return tmp;
  }
  function substringBefore(_this__u8e3s4, delimiter, missingDelimiterValue) {
    missingDelimiterValue = missingDelimiterValue === VOID ? _this__u8e3s4 : missingDelimiterValue;
    var index = indexOf_2(_this__u8e3s4, delimiter);
    var tmp;
    if (index === -1) {
      tmp = missingDelimiterValue;
    } else {
      // Inline function 'kotlin.text.substring' call
      // Inline function 'kotlin.js.asDynamic' call
      tmp = _this__u8e3s4.substring(0, index);
    }
    return tmp;
  }
  function substringAfter(_this__u8e3s4, delimiter, missingDelimiterValue) {
    missingDelimiterValue = missingDelimiterValue === VOID ? _this__u8e3s4 : missingDelimiterValue;
    var index = indexOf_2(_this__u8e3s4, delimiter);
    var tmp;
    if (index === -1) {
      tmp = missingDelimiterValue;
    } else {
      // Inline function 'kotlin.text.substring' call
      var startIndex = index + 1 | 0;
      var endIndex = _this__u8e3s4.length;
      // Inline function 'kotlin.js.asDynamic' call
      tmp = _this__u8e3s4.substring(startIndex, endIndex);
    }
    return tmp;
  }
  function trimEnd(_this__u8e3s4, chars) {
    // Inline function 'kotlin.text.trimEnd' call
    var tmp$ret$1;
    $l$block: {
      // Inline function 'kotlin.text.trimEnd' call
      var this_0 = isCharSequence(_this__u8e3s4) ? _this__u8e3s4 : THROW_CCE();
      var inductionVariable = charSequenceLength(this_0) - 1 | 0;
      if (0 <= inductionVariable)
        do {
          var index = inductionVariable;
          inductionVariable = inductionVariable + -1 | 0;
          // Inline function 'kotlin.text.trimEnd.<anonymous>' call
          var it = charSequenceGet(this_0, index);
          if (!contains_0(chars, it)) {
            tmp$ret$1 = charSequenceSubSequence(this_0, 0, index + 1 | 0);
            break $l$block;
          }
        }
         while (0 <= inductionVariable);
      tmp$ret$1 = '';
    }
    return toString_1(tmp$ret$1);
  }
  function padEnd(_this__u8e3s4, length, padChar) {
    padChar = padChar === VOID ? _Char___init__impl__6a9atx(32) : padChar;
    return toString_1(padEnd_0(isCharSequence(_this__u8e3s4) ? _this__u8e3s4 : THROW_CCE(), length, padChar));
  }
  function indexOf_2(_this__u8e3s4, char, startIndex, ignoreCase) {
    startIndex = startIndex === VOID ? 0 : startIndex;
    ignoreCase = ignoreCase === VOID ? false : ignoreCase;
    var tmp;
    var tmp_0;
    if (ignoreCase) {
      tmp_0 = true;
    } else {
      tmp_0 = !(typeof _this__u8e3s4 === 'string');
    }
    if (tmp_0) {
      // Inline function 'kotlin.charArrayOf' call
      var tmp$ret$0 = charArrayOf([char]);
      tmp = indexOfAny(_this__u8e3s4, tmp$ret$0, startIndex, ignoreCase);
    } else {
      // Inline function 'kotlin.text.nativeIndexOf' call
      // Inline function 'kotlin.text.nativeIndexOf' call
      var str = toString(char);
      // Inline function 'kotlin.js.asDynamic' call
      tmp = _this__u8e3s4.indexOf(str, startIndex);
    }
    return tmp;
  }
  function contains_1(_this__u8e3s4, other, ignoreCase) {
    ignoreCase = ignoreCase === VOID ? false : ignoreCase;
    var tmp;
    if (typeof other === 'string') {
      tmp = indexOf_1(_this__u8e3s4, other, VOID, ignoreCase) >= 0;
    } else {
      tmp = indexOf_3(_this__u8e3s4, other, 0, charSequenceLength(_this__u8e3s4), ignoreCase) >= 0;
    }
    return tmp;
  }
  function padStart(_this__u8e3s4, length, padChar) {
    padChar = padChar === VOID ? _Char___init__impl__6a9atx(32) : padChar;
    return toString_1(padStart_0(isCharSequence(_this__u8e3s4) ? _this__u8e3s4 : THROW_CCE(), length, padChar));
  }
  function split_0(_this__u8e3s4, delimiter, ignoreCase, limit) {
    requireNonNegativeLimit(limit);
    var currentOffset = 0;
    var nextIndex = indexOf_1(_this__u8e3s4, delimiter, currentOffset, ignoreCase);
    if (nextIndex === -1 ? true : limit === 1) {
      return listOf(toString_1(_this__u8e3s4));
    }
    var isLimited = limit > 0;
    var result = ArrayList_init_$Create$_0(isLimited ? coerceAtMost(limit, 10) : 10);
    $l$loop: do {
      // Inline function 'kotlin.text.substring' call
      var startIndex = currentOffset;
      var endIndex = nextIndex;
      var tmp$ret$0 = toString_1(charSequenceSubSequence(_this__u8e3s4, startIndex, endIndex));
      result.add_utx5q5_k$(tmp$ret$0);
      currentOffset = nextIndex + delimiter.length | 0;
      if (isLimited ? result.get_size_woubt6_k$() === (limit - 1 | 0) : false)
        break $l$loop;
      nextIndex = indexOf_1(_this__u8e3s4, delimiter, currentOffset, ignoreCase);
    }
     while (!(nextIndex === -1));
    // Inline function 'kotlin.text.substring' call
    var startIndex_0 = currentOffset;
    var endIndex_0 = charSequenceLength(_this__u8e3s4);
    var tmp$ret$1 = toString_1(charSequenceSubSequence(_this__u8e3s4, startIndex_0, endIndex_0));
    result.add_utx5q5_k$(tmp$ret$1);
    return result;
  }
  function substring(_this__u8e3s4, range) {
    return toString_1(charSequenceSubSequence(_this__u8e3s4, range.get_start_iypx6h_k$(), range.get_endInclusive_r07xpi_k$() + 1 | 0));
  }
  function rangesDelimitedBy(_this__u8e3s4, delimiters, startIndex, ignoreCase, limit) {
    startIndex = startIndex === VOID ? 0 : startIndex;
    ignoreCase = ignoreCase === VOID ? false : ignoreCase;
    limit = limit === VOID ? 0 : limit;
    requireNonNegativeLimit(limit);
    return new DelimitedRangesSequence(_this__u8e3s4, startIndex, limit, rangesDelimitedBy$lambda(delimiters, ignoreCase));
  }
  function indexOf_3(_this__u8e3s4, other, startIndex, endIndex, ignoreCase, last) {
    last = last === VOID ? false : last;
    var indices = !last ? numberRangeToNumber(coerceAtLeast(startIndex, 0), coerceAtMost(endIndex, charSequenceLength(_this__u8e3s4))) : downTo(coerceAtMost(startIndex, get_lastIndex_2(_this__u8e3s4)), coerceAtLeast(endIndex, 0));
    var tmp;
    if (typeof _this__u8e3s4 === 'string') {
      tmp = typeof other === 'string';
    } else {
      tmp = false;
    }
    if (tmp) {
      var inductionVariable = indices.first_1;
      var last_0 = indices.last_1;
      var step = indices.step_1;
      if ((step > 0 ? inductionVariable <= last_0 : false) ? true : step < 0 ? last_0 <= inductionVariable : false)
        do {
          var index = inductionVariable;
          inductionVariable = inductionVariable + step | 0;
          if (regionMatches(other, 0, _this__u8e3s4, index, charSequenceLength(other), ignoreCase))
            return index;
        }
         while (!(index === last_0));
    } else {
      var inductionVariable_0 = indices.first_1;
      var last_1 = indices.last_1;
      var step_0 = indices.step_1;
      if ((step_0 > 0 ? inductionVariable_0 <= last_1 : false) ? true : step_0 < 0 ? last_1 <= inductionVariable_0 : false)
        do {
          var index_0 = inductionVariable_0;
          inductionVariable_0 = inductionVariable_0 + step_0 | 0;
          if (regionMatchesImpl(other, 0, _this__u8e3s4, index_0, charSequenceLength(other), ignoreCase))
            return index_0;
        }
         while (!(index_0 === last_1));
    }
    return -1;
  }
  function trim(_this__u8e3s4) {
    // Inline function 'kotlin.text.trim' call
    var startIndex = 0;
    var endIndex = charSequenceLength(_this__u8e3s4) - 1 | 0;
    var startFound = false;
    $l$loop: while (startIndex <= endIndex) {
      var index = !startFound ? startIndex : endIndex;
      var match = isWhitespace(charSequenceGet(_this__u8e3s4, index));
      if (!startFound) {
        if (!match)
          startFound = true;
        else
          startIndex = startIndex + 1 | 0;
      } else {
        if (!match)
          break $l$loop;
        else
          endIndex = endIndex - 1 | 0;
      }
    }
    return charSequenceSubSequence(_this__u8e3s4, startIndex, endIndex + 1 | 0);
  }
  function padEnd_0(_this__u8e3s4, length, padChar) {
    padChar = padChar === VOID ? _Char___init__impl__6a9atx(32) : padChar;
    if (length < 0)
      throw IllegalArgumentException_init_$Create$_0('Desired length ' + length + ' is less than zero.');
    if (length <= charSequenceLength(_this__u8e3s4))
      return charSequenceSubSequence(_this__u8e3s4, 0, charSequenceLength(_this__u8e3s4));
    var sb = StringBuilder_init_$Create$(length);
    sb.append_jgojdo_k$(_this__u8e3s4);
    var inductionVariable = 1;
    var last = length - charSequenceLength(_this__u8e3s4) | 0;
    if (inductionVariable <= last)
      do {
        var i = inductionVariable;
        inductionVariable = inductionVariable + 1 | 0;
        sb.append_58al37_k$(padChar);
      }
       while (!(i === last));
    return sb;
  }
  function indexOfAny(_this__u8e3s4, chars, startIndex, ignoreCase) {
    startIndex = startIndex === VOID ? 0 : startIndex;
    ignoreCase = ignoreCase === VOID ? false : ignoreCase;
    var tmp;
    if (!ignoreCase ? chars.length === 1 : false) {
      tmp = typeof _this__u8e3s4 === 'string';
    } else {
      tmp = false;
    }
    if (tmp) {
      var char = single(chars);
      // Inline function 'kotlin.text.nativeIndexOf' call
      // Inline function 'kotlin.text.nativeIndexOf' call
      var str = toString(char);
      // Inline function 'kotlin.js.asDynamic' call
      return _this__u8e3s4.indexOf(str, startIndex);
    }
    var inductionVariable = coerceAtLeast(startIndex, 0);
    var last = get_lastIndex_2(_this__u8e3s4);
    if (inductionVariable <= last)
      do {
        var index = inductionVariable;
        inductionVariable = inductionVariable + 1 | 0;
        var charAtIndex = charSequenceGet(_this__u8e3s4, index);
        var tmp$ret$4;
        $l$block: {
          // Inline function 'kotlin.collections.any' call
          var inductionVariable_0 = 0;
          var last_0 = chars.length;
          while (inductionVariable_0 < last_0) {
            var element = chars[inductionVariable_0];
            inductionVariable_0 = inductionVariable_0 + 1 | 0;
            // Inline function 'kotlin.text.indexOfAny.<anonymous>' call
            if (equals_0(element, charAtIndex, ignoreCase)) {
              tmp$ret$4 = true;
              break $l$block;
            }
          }
          tmp$ret$4 = false;
        }
        if (tmp$ret$4)
          return index;
      }
       while (!(index === last));
    return -1;
  }
  function padStart_0(_this__u8e3s4, length, padChar) {
    padChar = padChar === VOID ? _Char___init__impl__6a9atx(32) : padChar;
    if (length < 0)
      throw IllegalArgumentException_init_$Create$_0('Desired length ' + length + ' is less than zero.');
    if (length <= charSequenceLength(_this__u8e3s4))
      return charSequenceSubSequence(_this__u8e3s4, 0, charSequenceLength(_this__u8e3s4));
    var sb = StringBuilder_init_$Create$(length);
    var inductionVariable = 1;
    var last = length - charSequenceLength(_this__u8e3s4) | 0;
    if (inductionVariable <= last)
      do {
        var i = inductionVariable;
        inductionVariable = inductionVariable + 1 | 0;
        sb.append_58al37_k$(padChar);
      }
       while (!(i === last));
    sb.append_jgojdo_k$(_this__u8e3s4);
    return sb;
  }
  function requireNonNegativeLimit(limit) {
    // Inline function 'kotlin.contracts.contract' call
    var tmp;
    if (!(limit >= 0)) {
      // Inline function 'kotlin.text.requireNonNegativeLimit.<anonymous>' call
      var message = 'Limit must be non-negative, but was ' + limit;
      throw IllegalArgumentException_init_$Create$_0(toString_1(message));
    }
    return tmp;
  }
  function calcNext_1($this) {
    if ($this.nextSearchIndex_1 < 0) {
      $this.nextState_1 = 0;
      $this.nextItem_1 = null;
    } else {
      var tmp;
      var tmp_0;
      if ($this.this$0__1.limit_1 > 0) {
        $this.counter_1 = $this.counter_1 + 1 | 0;
        tmp_0 = $this.counter_1 >= $this.this$0__1.limit_1;
      } else {
        tmp_0 = false;
      }
      if (tmp_0) {
        tmp = true;
      } else {
        tmp = $this.nextSearchIndex_1 > charSequenceLength($this.this$0__1.input_1);
      }
      if (tmp) {
        $this.nextItem_1 = numberRangeToNumber($this.currentStartIndex_1, get_lastIndex_2($this.this$0__1.input_1));
        $this.nextSearchIndex_1 = -1;
      } else {
        var match = $this.this$0__1.getNextMatch_1($this.this$0__1.input_1, $this.nextSearchIndex_1);
        if (match == null) {
          $this.nextItem_1 = numberRangeToNumber($this.currentStartIndex_1, get_lastIndex_2($this.this$0__1.input_1));
          $this.nextSearchIndex_1 = -1;
        } else {
          var index = match.component1_7eebsc_k$();
          var length = match.component2_7eebsb_k$();
          $this.nextItem_1 = until($this.currentStartIndex_1, index);
          $this.currentStartIndex_1 = index + length | 0;
          $this.nextSearchIndex_1 = $this.currentStartIndex_1 + (length === 0 ? 1 : 0) | 0;
        }
      }
      $this.nextState_1 = 1;
    }
  }
  function DelimitedRangesSequence$iterator$1(this$0) {
    this.this$0__1 = this$0;
    this.nextState_1 = -1;
    this.currentStartIndex_1 = coerceIn_0(this$0.startIndex_1, 0, charSequenceLength(this$0.input_1));
    this.nextSearchIndex_1 = this.currentStartIndex_1;
    this.nextItem_1 = null;
    this.counter_1 = 0;
  }
  protoOf(DelimitedRangesSequence$iterator$1).next_20eer_k$ = function () {
    if (this.nextState_1 === -1) {
      calcNext_1(this);
    }
    if (this.nextState_1 === 0)
      throw NoSuchElementException_init_$Create$();
    var tmp = this.nextItem_1;
    var result = tmp instanceof IntRange ? tmp : THROW_CCE();
    this.nextItem_1 = null;
    this.nextState_1 = -1;
    return result;
  };
  protoOf(DelimitedRangesSequence$iterator$1).hasNext_bitz1p_k$ = function () {
    if (this.nextState_1 === -1) {
      calcNext_1(this);
    }
    return this.nextState_1 === 1;
  };
  function DelimitedRangesSequence(input, startIndex, limit, getNextMatch) {
    this.input_1 = input;
    this.startIndex_1 = startIndex;
    this.limit_1 = limit;
    this.getNextMatch_1 = getNextMatch;
  }
  protoOf(DelimitedRangesSequence).iterator_jk1svi_k$ = function () {
    return new DelimitedRangesSequence$iterator$1(this);
  };
  function regionMatchesImpl(_this__u8e3s4, thisOffset, other, otherOffset, length, ignoreCase) {
    if (((otherOffset < 0 ? true : thisOffset < 0) ? true : thisOffset > (charSequenceLength(_this__u8e3s4) - length | 0)) ? true : otherOffset > (charSequenceLength(other) - length | 0)) {
      return false;
    }
    var inductionVariable = 0;
    if (inductionVariable < length)
      do {
        var index = inductionVariable;
        inductionVariable = inductionVariable + 1 | 0;
        if (!equals_0(charSequenceGet(_this__u8e3s4, thisOffset + index | 0), charSequenceGet(other, otherOffset + index | 0), ignoreCase))
          return false;
      }
       while (inductionVariable < length);
    return true;
  }
  function get_indices_1(_this__u8e3s4) {
    return numberRangeToNumber(0, charSequenceLength(_this__u8e3s4) - 1 | 0);
  }
  function rangesDelimitedBy$lambda($delimiters, $ignoreCase) {
    return function ($this$$receiver, currentIndex) {
      // Inline function 'kotlin.let' call
      // Inline function 'kotlin.contracts.contract' call
      // Inline function 'kotlin.text.rangesDelimitedBy.<anonymous>.<anonymous>' call
      var it = indexOfAny($this$$receiver, $delimiters, currentIndex, $ignoreCase);
      return it < 0 ? null : to(it, 1);
    };
  }
  function UnsafeLazyImpl(initializer) {
    this.initializer_1 = initializer;
    this._value_1 = UNINITIALIZED_VALUE_instance;
  }
  protoOf(UnsafeLazyImpl).get_value_j01efc_k$ = function () {
    if (this._value_1 === UNINITIALIZED_VALUE_instance) {
      this._value_1 = ensureNotNull(this.initializer_1)();
      this.initializer_1 = null;
    }
    var tmp = this._value_1;
    return (tmp == null ? true : !(tmp == null)) ? tmp : THROW_CCE();
  };
  protoOf(UnsafeLazyImpl).isInitialized_2wsk3a_k$ = function () {
    return !(this._value_1 === UNINITIALIZED_VALUE_instance);
  };
  protoOf(UnsafeLazyImpl).toString = function () {
    return this.isInitialized_2wsk3a_k$() ? toString_0(this.get_value_j01efc_k$()) : 'Lazy value not initialized yet.';
  };
  function UNINITIALIZED_VALUE() {
  }
  var UNINITIALIZED_VALUE_instance;
  function UNINITIALIZED_VALUE_getInstance() {
    return UNINITIALIZED_VALUE_instance;
  }
  function Pair(first, second) {
    this.first_1 = first;
    this.second_1 = second;
  }
  protoOf(Pair).toString = function () {
    return '(' + this.first_1 + ', ' + this.second_1 + ')';
  };
  protoOf(Pair).component1_7eebsc_k$ = function () {
    return this.first_1;
  };
  protoOf(Pair).component2_7eebsb_k$ = function () {
    return this.second_1;
  };
  protoOf(Pair).hashCode = function () {
    var result = this.first_1 == null ? 0 : hashCode(this.first_1);
    result = imul(result, 31) + (this.second_1 == null ? 0 : hashCode(this.second_1)) | 0;
    return result;
  };
  protoOf(Pair).equals = function (other) {
    if (this === other)
      return true;
    if (!(other instanceof Pair))
      return false;
    var tmp0_other_with_cast = other instanceof Pair ? other : THROW_CCE();
    if (!equals(this.first_1, tmp0_other_with_cast.first_1))
      return false;
    if (!equals(this.second_1, tmp0_other_with_cast.second_1))
      return false;
    return true;
  };
  function to(_this__u8e3s4, that) {
    return new Pair(_this__u8e3s4, that);
  }
  function Triple(first, second, third) {
    this.first_1 = first;
    this.second_1 = second;
    this.third_1 = third;
  }
  protoOf(Triple).toString = function () {
    return '(' + this.first_1 + ', ' + this.second_1 + ', ' + this.third_1 + ')';
  };
  protoOf(Triple).component1_7eebsc_k$ = function () {
    return this.first_1;
  };
  protoOf(Triple).component2_7eebsb_k$ = function () {
    return this.second_1;
  };
  protoOf(Triple).component3_7eebsa_k$ = function () {
    return this.third_1;
  };
  protoOf(Triple).hashCode = function () {
    var result = this.first_1 == null ? 0 : hashCode(this.first_1);
    result = imul(result, 31) + (this.second_1 == null ? 0 : hashCode(this.second_1)) | 0;
    result = imul(result, 31) + (this.third_1 == null ? 0 : hashCode(this.third_1)) | 0;
    return result;
  };
  protoOf(Triple).equals = function (other) {
    if (this === other)
      return true;
    if (!(other instanceof Triple))
      return false;
    var tmp0_other_with_cast = other instanceof Triple ? other : THROW_CCE();
    if (!equals(this.first_1, tmp0_other_with_cast.first_1))
      return false;
    if (!equals(this.second_1, tmp0_other_with_cast.second_1))
      return false;
    if (!equals(this.third_1, tmp0_other_with_cast.third_1))
      return false;
    return true;
  };
  function _UInt___init__impl__l7qpdl(data) {
    return data;
  }
  function _UInt___get_data__impl__f0vqqw($this) {
    return $this;
  }
  function _UShort___init__impl__jigrne(data) {
    return data;
  }
  function _UShort___get_data__impl__g0245($this) {
    return $this;
  }
  function toString_4(_this__u8e3s4, radix) {
    // Inline function 'kotlin.UInt.toLong' call
    var tmp$ret$0 = toLong(_UInt___get_data__impl__f0vqqw(_this__u8e3s4)).and_5hkqyb_k$(new Long(-1, 0));
    return toString_2(tmp$ret$0, radix);
  }
  function Companion_12() {
    this.TAKE_DP_1 = 4.0;
  }
  var Companion_instance_12;
  function Companion_getInstance_12() {
    return Companion_instance_12;
  }
  function Sample(t, x, y) {
    this.t_1 = t;
    this.x_1 = x;
    this.y_1 = y;
  }
  function follow($this, id) {
    var tmp0_elvis_lhs = $this.waiting_1.remove_gppy8k_k$(id);
    var tmp;
    if (tmp0_elvis_lhs == null) {
      return Unit_instance;
    } else {
      tmp = tmp0_elvis_lhs;
    }
    var w = tmp;
    $this.active_1 = id;
    $this.down_1(w.get_c1px32_k$(0).t_1, w.get_c1px32_k$(0).x_1, w.get_c1px32_k$(0).y_1);
    var inductionVariable = 1;
    var last = w.get_size_woubt6_k$();
    if (inductionVariable < last)
      do {
        var i = inductionVariable;
        inductionVariable = inductionVariable + 1 | 0;
        $this.move_1(w.get_c1px32_k$(i).t_1, w.get_c1px32_k$(i).x_1, w.get_c1px32_k$(i).y_1);
      }
       while (inductionVariable < last);
  }
  function Fingers(down, move, end) {
    this.down_1 = down;
    this.move_1 = move;
    this.end_1 = end;
    this.active_1 = -1;
    this.waiting_1 = LinkedHashMap_init_$Create$();
  }
  protoOf(Fingers).down_gybubm_k$ = function (id, t, x, y) {
    if (this.active_1 >= 0) {
      this.waiting_1.remove_gppy8k_k$(id);
      // Inline function 'kotlin.collections.set' call
      var this_0 = this.waiting_1;
      var value = arrayListOf([new Sample(t, x, y)]);
      this_0.put_4fpzoq_k$(id, value);
    } else {
      this.active_1 = id;
      this.down_1(t, x, y);
    }
  };
  protoOf(Fingers).move_codeul_k$ = function (id, t, x, y) {
    if (id === this.active_1) {
      this.move_1(t, x, y);
      return Unit_instance;
    }
    var tmp0_elvis_lhs = this.waiting_1.get_wei43m_k$(id);
    var tmp;
    if (tmp0_elvis_lhs == null) {
      return Unit_instance;
    } else {
      tmp = tmp0_elvis_lhs;
    }
    var w = tmp;
    w.add_utx5q5_k$(new Sample(t, x, y));
    // Inline function 'kotlin.math.hypot' call
    var x_0 = x - w.get_c1px32_k$(0).x_1;
    var y_0 = y - w.get_c1px32_k$(0).y_1;
    if (hypot(x_0, y_0) >= 4.0) {
      this.end_1(t, 'steal', 0.0, 0.0);
      follow(this, id);
    }
  };
  protoOf(Fingers).up_8knbux_k$ = function (id, t, x, y) {
    if (!(id === this.active_1)) {
      this.waiting_1.remove_gppy8k_k$(id);
      return Unit_instance;
    }
    this.active_1 = -1;
    this.end_1(t, 'up', x, y);
    var tmp0_safe_receiver = lastOrNull(this.waiting_1.get_keys_wop4xp_k$());
    if (tmp0_safe_receiver == null)
      null;
    else {
      // Inline function 'kotlin.let' call
      // Inline function 'kotlin.contracts.contract' call
      follow(this, tmp0_safe_receiver);
    }
  };
  protoOf(Fingers).cancel_1sn5ty_k$ = function (t) {
    if (this.active_1 >= 0)
      this.end_1(t, 'cancel', 0.0, 0.0);
    this.active_1 = -1;
    this.waiting_1.clear_j9egeb_k$();
  };
  function Companion_13() {
    Companion_instance_13 = this;
    this.COLS_1 = 21;
    this.ROWS_1 = 13;
    this.EMPTY_1 = 0;
    this.HEAD_1 = 1;
    this.TAIL_1 = 2;
    this.HARP_1 = 3;
    this.UP_1 = 0;
    this.RIGHT_1 = 1;
    this.DOWN_1 = 2;
    this.LEFT_1 = 3;
    this.MAX_WALL_SPEARS_1 = 6;
    this.MAX_SPINES_1 = 60;
    this.MAX_ATTACKERS_1 = 69;
    this.ANIM_INTERVAL_MS_1 = new Long(110, 0);
    this.TICK_MS_1 = new Long(45, 0);
    this.TICK_NS_1 = new Long(46875000, 0);
  }
  var Companion_instance_13;
  function Companion_getInstance_13() {
    if (Companion_instance_13 == null)
      new Companion_13();
    return Companion_instance_13;
  }
  function MlModel() {
    MlModel_instance = this;
    this.NAME_1 = 'MNW1';
    var tmp = this;
    // Inline function 'kotlin.arrayOf' call
    // Inline function 'kotlin.doubleArrayOf' call
    var tmp_0 = new Float64Array([-0.0016161148615376638, 0.010859674680790491, -0.03865730994232182, -0.004276963432838631, 0.029108120438930258, -0.04744446696998053, -0.024453085570871835, -0.03343812395249788, -0.06732389903844269, -0.02081398435313071, -0.14903338560384907, -0.03410024016280584, -0.0029757207725044947, -0.0026702779985017995, -0.19406238464231595, -0.015700332885912608, -0.04292041790230369]);
    // Inline function 'kotlin.doubleArrayOf' call
    var tmp_1 = new Float64Array([-0.05792822474560005, 0.010547133642800376, -0.146990486441328, -0.0872849515792073, 0.09093390976797619, 0.0709647998703205, 0.056958187084842814, -0.34962096888079164, -0.49183908972301005, -0.18780784379410906, 0.06960814384494894, -0.12554683081009918, -0.07061175325349932, 0.1112854215446167, -0.028764864448735383, -0.15500638114883616, 0.11248955115756196]);
    // Inline function 'kotlin.doubleArrayOf' call
    var tmp_2 = new Float64Array([-0.30888339983971835, -0.7179526625159935, -0.4962187556607462, -0.5311618279451814, -0.8563560936899984, -0.6566117141227152, -0.36181349651712175, -1.1871637427248152, -0.9313694802724001, 0.08926547664034858, -0.3124960403049017, -0.48078422782791325, 0.2513023971569243, 0.44369469129579897, -0.21132829899601724, 0.34267708678892933, 1.105150107885577]);
    // Inline function 'kotlin.doubleArrayOf' call
    var tmp_3 = new Float64Array([0.1850553916199531, -0.5180574424007202, -0.22756622039876992, 0.5818498396323319, -0.5535704275028993, 0.10977157231048427, 0.29168284518961757, -0.43995932595155834, 0.09968910154885884, 0.1804543393387891, -0.05320222925777293, 0.04984420828429329, -0.26865737749924146, 0.22732252354752283, -0.18431659068257608, 0.1768259357792337, 0.5367886851606873]);
    // Inline function 'kotlin.doubleArrayOf' call
    var tmp_4 = new Float64Array([-0.5315426671642904, 1.033211098119442, 0.7364841583349006, -1.412804401961238, 0.5828066081788422, 0.44946016598264293, -0.4359241078800554, 0.5625705706900275, 0.08356561490495955, 0.2786872619061747, 0.1386886693499302, 0.14655415530635144, 1.0147689740680528, 0.20696075583883836, 0.2098014248141808, -0.13566296226613936, -0.13281372636105301]);
    // Inline function 'kotlin.doubleArrayOf' call
    var tmp_5 = new Float64Array([0.2407684363834041, -0.4598379431340282, -0.20251318808047286, 0.48676812050746465, -0.32445794411247064, -0.002136118513390599, 0.3259155122845598, -0.21363926598680202, 0.07892070559384327, 0.33352426641458627, -0.1780143867212644, 0.14182841743686914, -0.20141467396408605, 0.00875988122367216, 0.04187154241197411, 0.13050449657438057, 0.4789081009160782]);
    // Inline function 'kotlin.doubleArrayOf' call
    var tmp_6 = new Float64Array([0.2512676167638333, -0.42734639104632577, 0.004001556186451122, 0.46972642303085227, -0.5139294226127632, -0.17149863397697715, 0.6249725274945921, -0.282508826179787, 0.048612848996461164, 0.197230486287992, -0.18052457089997484, 0.3551801705800578, -0.1406089922230454, 0.1541888257376884, -0.21172453704873484, 0.23126789054030278, 0.24303264898385138]);
    // Inline function 'kotlin.doubleArrayOf' call
    var tmp_7 = new Float64Array([-0.35223520389237006, 0.8757460205376102, 0.4731324327781142, -0.9692885046221719, 0.6318836589284499, 0.4418922911187913, -0.3647384382326879, 0.20169787638787953, 0.15007717930284512, 0.23886798734681855, 0.07535216118399111, 0.09902640405048647, 0.6617104853868773, 0.12381163048047607, 0.28110833123011536, -0.06472541679567562, -0.11103077634415863]);
    // Inline function 'kotlin.doubleArrayOf' call
    var tmp_8 = new Float64Array([-0.36617222696391344, 0.7663121457294106, 0.49260585502811255, -0.97091096506045, 0.4539812385898527, 0.30220307071531577, -0.31526979746028827, 0.30136502606559173, 0.014533341693568815, 0.2483153575466227, 0.03106746212912868, 0.13180811965740158, 0.7001742267547115, 0.12445475117582135, 0.28033825053597816, -0.07024040277682093, -0.10161072398759392]);
    // Inline function 'kotlin.doubleArrayOf' call
    var tmp_9 = new Float64Array([-0.046071595014234606, 0.0785550735451629, 0.04156655529609753, -0.0813218387395654, 0.04996364351591783, 0.013805261640381646, -0.10077934523944515, 0.0684681683716855, 0.051442164399884575, -0.0463689761001542, 0.08117985263192652, 0.06116735937529376, 0.09326213538127179, -0.10709885223022779, 0.16033601858545862, 0.02793494240451726, 0.018132123288894644]);
    // Inline function 'kotlin.doubleArrayOf' call
    var tmp_10 = new Float64Array([0.19581645060959235, -0.4620643286176155, -0.20583311523082312, 0.4161621616665788, -0.543911738526878, -0.026523792492747545, 0.14620225014715746, -0.4063758996579726, 0.11823391658800524, 0.3303914774059385, -0.05505802778958038, 0.12288087465158468, -0.216896301962084, 0.39807813507034673, -0.09333685895696439, 0.06529622872434601, 0.3306171877722676]);
    // Inline function 'kotlin.doubleArrayOf' call
    var tmp_11 = new Float64Array([-0.2284449584027747, 0.36843348813854704, 0.3344226309922133, -0.623219995808261, 0.5592129346168632, 0.3533513653698193, -0.48840981383197357, 0.301712419501161, -0.06754918026686058, 0.1684828650024664, 0.20477014606549004, 0.22609007417552723, 0.35424620037177856, 0.19742105964295165, 0.39272764023745965, -0.05373749404297346, -0.017445897853223306]);
    // Inline function 'kotlin.doubleArrayOf' call
    var tmp_12 = new Float64Array([0.27328039515118774, -0.6353638280675583, -0.3205140214044634, 0.8327388481977246, -0.5047610362334376, -0.04471314440384148, 0.4349199381123624, -0.25747767080166334, 0.1501025786373943, 0.05812577609548991, 0.06859979937823703, 0.06507299308981652, -0.3151832516790351, 0.09853501951743432, -0.020527784679062917, 0.1844984549465431, 0.4176953527941961]);
    // Inline function 'kotlin.doubleArrayOf' call
    var tmp_13 = new Float64Array([-0.20660581397811825, -0.4882650951519741, -0.31403513263818716, -0.311626865812034, -0.761196976755954, -0.5171644153706965, -0.05138801707722031, -0.8244277369851839, -0.422409900330547, 0.219776990246536, 0.12171546126671795, -0.5088425755895238, -0.32011692665311275, 0.7604907411702396, -0.08256825641805053, 0.42532149653380286, 0.4514940522906999]);
    // Inline function 'kotlin.doubleArrayOf' call
    var tmp_14 = new Float64Array([0.36733777281302976, -0.47681500410813304, -0.27851802276705145, 0.9362379358574169, -0.2569430574378715, -0.07162432820401468, 0.5414181385218128, 0.06518516370406274, 0.22833008970107876, 0.1895657385619083, 0.20147287234508077, 0.14870514698084353, -0.7251414681029997, -0.12704973920947413, 0.4120718825041405, 0.26544893863301583, 0.26122784656104486]);
    // Inline function 'kotlin.doubleArrayOf' call
    // Inline function 'kotlin.js.unsafeCast' call
    // Inline function 'kotlin.js.asDynamic' call
    tmp.W1__1 = [tmp_0, tmp_1, tmp_2, tmp_3, tmp_4, tmp_5, tmp_6, tmp_7, tmp_8, tmp_9, tmp_10, tmp_11, tmp_12, tmp_13, tmp_14, new Float64Array([0.194882062033094, -0.5601685407016533, -0.13509265591969374, 0.5008341542821722, -0.3976964503962761, -0.050305191338718656, 0.41739462451771114, -0.4208997961200052, 0.04469630471423711, 0.2103987480463673, -0.22073636100969263, 0.24762276497321645, -0.12138566691627758, 0.3417616245004647, -0.15240631360773926, 0.13846634672397526, 0.49005882165288794])];
    var tmp_15 = this;
    // Inline function 'kotlin.doubleArrayOf' call
    tmp_15.B1__1 = new Float64Array([-0.045612945008058285, -0.18873627720469205, 1.0705084694694138, 0.4181085651462736, -0.13956477313200172, 0.3682434008734491, 0.4239749075214306, -0.10975174666680901, -0.10113997043328737, 0.018113614742830644, 0.4353859252236033, -0.051317107045799774, 0.461494783698801, 0.4514642541379426, 0.2500738667736677, 0.4358755287607169]);
    var tmp_16 = this;
    // Inline function 'kotlin.doubleArrayOf' call
    tmp_16.V_1 = new Float64Array([-0.07597289010504522, 0.06948752854032834, -1.799813635029933, -0.6511681945157823, 1.6654911462002537, -0.4788628670660505, -0.6399148325462581, 1.070211501603106, 1.1673800960802827, 0.1759540430534613, -0.5079739538153866, 0.608009072786746, -0.8361194859279099, -1.505363823950037, -1.0105290045260684, -0.5651040457583998]);
    this.MODEL_1 = new MlpTurnModel(this.W1__1, this.B1__1, this.V_1, false);
    this.SPEC_1 = '{"name":"MNW1","type":"non-linear turn policy (one hidden layer) over finger movement only, without the back answer","recognizer":"LearnedRecognizer (app/src/main/java/com/davidsnake/game/Recognizers.kt); Python twin: tools/simlearn.py Policy + features","turn_mode":"STEP_SAFE","hold_uturn":true,"input":"the current stroke\'s finger samples (time ms; x, y in dp rounded to 0.1 dp, as logged) and David\'s heading (a queued turn counts)","decides":"once per game tick, just before it (the engine acts on a turn at the next tick), on the stroke\'s latest sample, if samples arrived since its last decision; a lifted or replaced stroke\'s last samples are decided at the next tick, and then a new stroke\'s samples wait one more tick","window_travel":"from the first sample at or after (t - window) to the latest sample t","features":["fwd40: finger travel along David\'s heading over the last 40 ms, per 20 dp","side40: finger travel to David\'s right over the last 40 ms, per 20 dp","|side40|: its size","fwd80: finger travel along David\'s heading over the last 80 ms, per 20 dp","side80: finger travel to David\'s right over the last 80 ms, per 20 dp","|side80|: its size","fwd160: finger travel along David\'s heading over the last 160 ms, per 20 dp","side160: finger travel to David\'s right over the last 160 ms, per 20 dp","|side160|: its size","fwd300: finger travel along David\'s heading over the last 300 ms, per 20 dp","side300: finger travel to David\'s right over the last 300 ms, per 20 dp","|side300|: its size","since: ms since the last-turn sample, at most 400, per 400","fwdSince: finger travel along the heading since the last-turn sample, per 40 dp","sideSince: finger travel to David\'s right since the last-turn sample, per 40 dp","|sideSince|: its size","bias: 1"],"side_features":[1,4,7,10,14],"scores":"none = 0; h(x) = relu(w1 x + b1); right = v . h(f); left = v . h(mirror(f)), mirror negating the side features; no back answer (a U-turn is two side turns); the highest wins, ties going to the first of none, right, left","commands":{"right":"turn to David\'s right (kind ml)","left":"turn to David\'s left (kind ml)"},"last_turn":"after a decision\'s commands run, if David\'s heading changed, the latest sample becomes the last-turn sample; it starts at the stroke\'s first sample","weights_sha256":"e380c79d8845c36e9c9cba2802556b970ab35eb41063849023ee03103c96c196","training":{"code":"tools/windowtable.py and tools/windowlearn.py at commit a2e0c30","command":"python3 tools/windowtable.py DavidSnake_InputLab_v1.10.63_2026-10-03_235821.txt DavidSnake_InputLab_v1.13.66_2026-10-04_003849.txt zDavidSnake_InputLab_v1.13.66_2026-10-08_130959.txt DavidSnake_Games_v1.15.72_2026-10-08_210016_12games.txt DavidSnake_Games_v1.15.73_2026-10-09_085006_24games.txt DavidSnake_Games_v1.15.73_2026-10-09_092805_15games.txt DavidSnake_Games_v1.15.73_2026-10-09_095916_29games.txt DavidSnake_Games_v1.15.87_2026-10-12_160745_55games.txt --out TABLE.pkl --delta 4 --alpha 0.9; python3 tools/windowlearn.py TABLE.pkl --hidden 16 --iters 600 --lr 0.01 --l2 0.0001 --init-seed 1 --holdout 0.3 --seed 1 --never-test DavidSnake_InputLab_v1.10.63_2026-10-03_235821.txt,DavidSnake_InputLab_v1.13.66_2026-10-04_003849.txt,zDavidSnake_InputLab_v1.13.66_2026-10-08_130959.txt --export","deterministic":"re-running the commands on the same files gives identical weights","data":[{"file":"DavidSnake_InputLab_v1.10.63_2026-10-03_235821.txt","sha256":"ce3aa1d5c28bedf8d648d86393db0dca7f748a77a3d70387f0f5be9f3e9d56c4","app":"1.10.63","session_start":"2026-10-03 23:58:21","games":19},{"file":"DavidSnake_InputLab_v1.13.66_2026-10-04_003849.txt","sha256":"ae2bfb32ae31e6054b597e117b891e2f597b109b0fcc0e400493b75e0dd8d3f6","app":"1.13.66","session_start":"2026-10-04 00:38:49","games":8},{"file":"zDavidSnake_InputLab_v1.13.66_2026-10-08_130959.txt","sha256":"2c987b86e9182b7f4304e059049130ab7447ed5c246efdd37456a8f075c9d15b","app":"1.13.66","session_start":"2026-10-08 13:09:59","games":14},{"file":"DavidSnake_Games_v1.15.72_2026-10-08_210016_12games.txt","sha256":"40b601854dd2b224fd71cfe854c059ecb5a2630dc7b2ff95caedc541a6aef6aa","app":"1.15.72","session_start":"2026-10-08 21:00:16","games":12},{"file":"DavidSnake_Games_v1.15.73_2026-10-09_085006_24games.txt","sha256":"d6d60de321b55200a0af6e9ed4df68f924e2d390dd0a2cf2070469c117224b53","app":"1.15.73","session_start":"2026-10-09 08:50:06","games":24},{"file":"DavidSnake_Games_v1.15.73_2026-10-09_092805_15games.txt","sha256":"4c5df9aa5674b8b6fb36aeea26d5f2c3ccac19b3ebc74e2aab6814501ea6535a","app":"1.15.73","session_start":"2026-10-09 09:28:05","games":15},{"file":"DavidSnake_Games_v1.15.73_2026-10-09_095916_29games.txt","sha256":"980ec6293a81d5a940f8762f19c4dafcbd9cf2a8bab2259b710ded22343a6437","app":"1.15.73","session_start":"2026-10-09 09:59:16","games":29},{"file":"DavidSnake_Games_v1.15.87_2026-10-12_160745_55games.txt","sha256":"634fcb3c12293d589aac32767aeb21aeff09f5b9eca78f15beb7e6253a154c39","app":"1.15.87","session_start":"2026-10-12 16:07:45","games":55}],"test_games":[{"file":"DavidSnake_Games_v1.15.72_2026-10-08_210016_12games.txt","game":6},{"file":"DavidSnake_Games_v1.15.72_2026-10-08_210016_12games.txt","game":7},{"file":"DavidSnake_Games_v1.15.72_2026-10-08_210016_12games.txt","game":8},{"file":"DavidSnake_Games_v1.15.72_2026-10-08_210016_12games.txt","game":9},{"file":"DavidSnake_Games_v1.15.72_2026-10-08_210016_12games.txt","game":10},{"file":"DavidSnake_Games_v1.15.72_2026-10-08_210016_12games.txt","game":11},{"file":"DavidSnake_Games_v1.15.73_2026-10-09_085006_24games.txt","game":15},{"file":"DavidSnake_Games_v1.15.73_2026-10-09_085006_24games.txt","game":18},{"file":"DavidSnake_Games_v1.15.73_2026-10-09_085006_24games.txt","game":19},{"file":"DavidSnake_Games_v1.15.73_2026-10-09_085006_24games.txt","game":20},{"file":"DavidSnake_Games_v1.15.73_2026-10-09_085006_24games.txt","game":21},{"file":"DavidSnake_Games_v1.15.73_2026-10-09_085006_24games.txt","game":22},{"file":"DavidSnake_Games_v1.15.73_2026-10-09_085006_24games.txt","game":23},{"file":"DavidSnake_Games_v1.15.73_2026-10-09_085006_24games.txt","game":32},{"file":"DavidSnake_Games_v1.15.73_2026-10-09_085006_24games.txt","game":33},{"file":"DavidSnake_Games_v1.15.73_2026-10-09_085006_24games.txt","game":34},{"file":"DavidSnake_Games_v1.15.73_2026-10-09_092805_15games.txt","game":40},{"file":"DavidSnake_Games_v1.15.73_2026-10-09_092805_15games.txt","game":42},{"file":"DavidSnake_Games_v1.15.73_2026-10-09_092805_15games.txt","game":44},{"file":"DavidSnake_Games_v1.15.73_2026-10-09_092805_15games.txt","game":46},{"file":"DavidSnake_Games_v1.15.73_2026-10-09_092805_15games.txt","game":47},{"file":"DavidSnake_Games_v1.15.73_2026-10-09_095916_29games.txt","game":53},{"file":"DavidSnake_Games_v1.15.73_2026-10-09_095916_29games.txt","game":60},{"file":"DavidSnake_Games_v1.15.73_2026-10-09_095916_29games.txt","game":61},{"file":"DavidSnake_Games_v1.15.73_2026-10-09_095916_29games.txt","game":67},{"file":"DavidSnake_Games_v1.15.73_2026-10-09_095916_29games.txt","game":69},{"file":"DavidSnake_Games_v1.15.73_2026-10-09_095916_29games.txt","game":73},{"file":"DavidSnake_Games_v1.15.73_2026-10-09_095916_29games.txt","game":77},{"file":"DavidSnake_Games_v1.15.73_2026-10-09_095916_29games.txt","game":79},{"file":"DavidSnake_Games_v1.15.87_2026-10-12_160745_55games.txt","game":81},{"file":"DavidSnake_Games_v1.15.87_2026-10-12_160745_55games.txt","game":82},{"file":"DavidSnake_Games_v1.15.87_2026-10-12_160745_55games.txt","game":85},{"file":"DavidSnake_Games_v1.15.87_2026-10-12_160745_55games.txt","game":86},{"file":"DavidSnake_Games_v1.15.87_2026-10-12_160745_55games.txt","game":89},{"file":"DavidSnake_Games_v1.15.87_2026-10-12_160745_55games.txt","game":91},{"file":"DavidSnake_Games_v1.15.87_2026-10-12_160745_55games.txt","game":94},{"file":"DavidSnake_Games_v1.15.87_2026-10-12_160745_55games.txt","game":95},{"file":"DavidSnake_Games_v1.15.87_2026-10-12_160745_55games.txt","game":97},{"file":"DavidSnake_Games_v1.15.87_2026-10-12_160745_55games.txt","game":100},{"file":"DavidSnake_Games_v1.15.87_2026-10-12_160745_55games.txt","game":102},{"file":"DavidSnake_Games_v1.15.87_2026-10-12_160745_55games.txt","game":106},{"file":"DavidSnake_Games_v1.15.87_2026-10-12_160745_55games.txt","game":112},{"file":"DavidSnake_Games_v1.15.87_2026-10-12_160745_55games.txt","game":113},{"file":"DavidSnake_Games_v1.15.87_2026-10-12_160745_55games.txt","game":119},{"file":"DavidSnake_Games_v1.15.87_2026-10-12_160745_55games.txt","game":120},{"file":"DavidSnake_Games_v1.15.87_2026-10-12_160745_55games.txt","game":122},{"file":"DavidSnake_Games_v1.15.87_2026-10-12_160745_55games.txt","game":124},{"file":"DavidSnake_Games_v1.15.87_2026-10-12_160745_55games.txt","game":129},{"file":"DavidSnake_Games_v1.15.87_2026-10-12_160745_55games.txt","game":130},{"file":"DavidSnake_Games_v1.15.87_2026-10-12_160745_55games.txt","game":131},{"file":"DavidSnake_Games_v1.15.87_2026-10-12_160745_55games.txt","game":132},{"file":"DavidSnake_Games_v1.15.87_2026-10-12_160745_55games.txt","game":133},{"file":"DavidSnake_Games_v1.15.87_2026-10-12_160745_55games.txt","game":134}],"method":"the window score alone (docs/window_training.md): every course of action in every window of the training games (no turn; a first turn at any decision tick, either way; then a second turn at any remaining decision tick, either way) is scored once with the Final score (the turns shifted together -4..4 ticks, 0.9 times the best shift plus 0.1 times the unshifted run); the model, read as a softmax policy over its three scores at each decision tick, has an expected Final score per window that is computed exactly over those courses, and Adam climbs its mean over the training windows from random initial weights. The model in the game is the argmax. Nothing is taken from the live game\'s turns","settings":{"delta":4,"alpha":0.9,"hidden":16,"fit_steps":600,"adam_lr":0.01,"l2":0.0001,"init_seed":1,"model":"mlp","no_back":true,"speed_input":false},"split":"the games listed in test_games were held out (not trained on): --holdout 0.3 --seed 1 --never-test DavidSnake_InputLab_v1.10.63_2026-10-03_235821.txt,DavidSnake_InputLab_v1.13.66_2026-10-04_003849.txt,zDavidSnake_InputLab_v1.13.66_2026-10-08_130959.txt in tools/simlearn.py split()","objective":{"windows":"one at every game tick in which the finger moved: its samples in the tick got 1 dp or more away from where it was at the end of the tick before (or from the touch-down); a resting finger, or none, starts nothing","input":"the finger samples of the first 250 ms from the window\'s start; then, if David turned, one more turn before his next regular step after the latest turn, which ends the input","run":"after the input David goes straight until he eats the harp or dies","harp":"+1 for eating the harp, whenever it happens (only the first); the run ends there","death":"-0.5 times exp(-(s - 1) / decay), s = steps from the window start to the death, decay by cause; a spear hitting David from the side (flying across the direction of his last step) costs nothing","death_decay_steps":{"hit the wall":1.0,"speared":3.7,"ran into the tail":1.0},"spears":"recorded throws aimed before the window started (throw tick <= start + 18)"},"result":"Trained on the window score alone (docs/window_training.md): tools/windowtable.py scored every course of action in every window of the 123 training games, tools/windowlearn.py climbed the mean expected Final score (tolerance 4, alpha 0.9) of the softmax policy from random weights (Adam, 600 iterations, the best of 3 starts by training score). Same 70/30 split as MNL1 (53 test games, played with ML-1). Per 1000 windows (every game tick with finger movement) on the test games: window score 308.4 (MNL1 304.4, ML-1 298.9; minus MNL1 +4.0, 90% range -1.0 to +8.7); Final score 385.5 (MNL1 379.2, ML-1 368.3; +6.3, +1.2 to +10.9). Training games: Final 402.4 (MNL1 394.4). Turns in 52% of the training windows (MNL1 50%). Still turns on the recorded lift-off flick that killed MNL1 (right-turn score +5.79; MNL1 +0.52, ML-1 -1.06). In the game from v1.20 (MNW2, its retraining under the later scoring rules, held v1.19)."},"w1":[[-0.0016161148615376638,0.010859674680790491,-0.03865730994232182,-0.004276963432838631,0.029108120438930258,-0.04744446696998053,-0.024453085570871835,-0.03343812395249788,-0.06732389903844269,-0.02081398435313071,-0.14903338560384907,-0.03410024016280584,-0.0029757207725044947,-0.0026702779985017995,-0.19406238464231595,-0.015700332885912608,-0.04292041790230369],[-0.05792822474560005,0.010547133642800376,-0.146990486441328,-0.0872849515792073,0.09093390976797619,0.0709647998703205,0.056958187084842814,-0.34962096888079164,-0.49183908972301005,-0.18780784379410906,0.06960814384494894,-0.12554683081009918,-0.07061175325349932,0.1112854215446167,-0.028764864448735383,-0.15500638114883616,0.11248955115756196],[-0.30888339983971835,-0.7179526625159935,-0.4962187556607462,-0.5311618279451814,-0.8563560936899984,-0.6566117141227152,-0.36181349651712175,-1.1871637427248152,-0.9313694802724001,0.08926547664034858,-0.3124960403049017,-0.48078422782791325,0.2513023971569243,0.44369469129579897,-0.21132829899601724,0.34267708678892933,1.105150107885577],[0.1850553916199531,-0.5180574424007202,-0.22756622039876992,0.5818498396323319,-0.5535704275028993,0.10977157231048427,0.29168284518961757,-0.43995932595155834,0.09968910154885884,0.1804543393387891,-0.05320222925777293,0.04984420828429329,-0.26865737749924146,0.22732252354752283,-0.18431659068257608,0.1768259357792337,0.5367886851606873],[-0.5315426671642904,1.033211098119442,0.7364841583349006,-1.412804401961238,0.5828066081788422,0.44946016598264293,-0.4359241078800554,0.5625705706900275,0.08356561490495955,0.2786872619061747,0.1386886693499302,0.14655415530635144,1.0147689740680528,0.20696075583883836,0.2098014248141808,-0.13566296226613936,-0.13281372636105301],[0.2407684363834041,-0.4598379431340282,-0.20251318808047286,0.48676812050746465,-0.32445794411247064,-0.002136118513390599,0.3259155122845598,-0.21363926598680202,0.07892070559384327,0.33352426641458627,-0.1780143867212644,0.14182841743686914,-0.20141467396408605,0.00875988122367216,0.04187154241197411,0.13050449657438057,0.4789081009160782],[0.2512676167638333,-0.42734639104632577,0.004001556186451122,0.46972642303085227,-0.5139294226127632,-0.17149863397697715,0.6249725274945921,-0.282508826179787,0.048612848996461164,0.197230486287992,-0.18052457089997484,0.3551801705800578,-0.1406089922230454,0.1541888257376884,-0.21172453704873484,0.23126789054030278,0.24303264898385138],[-0.35223520389237006,0.8757460205376102,0.4731324327781142,-0.9692885046221719,0.6318836589284499,0.4418922911187913,-0.3647384382326879,0.20169787638787953,0.15007717930284512,0.23886798734681855,0.07535216118399111,0.09902640405048647,0.6617104853868773,0.12381163048047607,0.28110833123011536,-0.06472541679567562,-0.11103077634415863],[-0.36617222696391344,0.7663121457294106,0.49260585502811255,-0.97091096506045,0.4539812385898527,0.30220307071531577,-0.31526979746028827,0.30136502606559173,0.014533341693568815,0.2483153575466227,0.03106746212912868,0.13180811965740158,0.7001742267547115,0.12445475117582135,0.28033825053597816,-0.07024040277682093,-0.10161072398759392],[-0.046071595014234606,0.0785550735451629,0.04156655529609753,-0.0813218387395654,0.04996364351591783,0.013805261640381646,-0.10077934523944515,0.0684681683716855,0.051442164399884575,-0.0463689761001542,0.08117985263192652,0.06116735937529376,0.09326213538127179,-0.10709885223022779,0.16033601858545862,0.02793494240451726,0.018132123288894644],[0.19581645060959235,-0.4620643286176155,-0.20583311523082312,0.4161621616665788,-0.543911738526878,-0.026523792492747545,0.14620225014715746,-0.4063758996579726,0.11823391658800524,0.3303914774059385,-0.05505802778958038,0.12288087465158468,-0.216896301962084,0.39807813507034673,-0.09333685895696439,0.06529622872434601,0.3306171877722676],[-0.2284449584027747,0.36843348813854704,0.3344226309922133,-0.623219995808261,0.5592129346168632,0.3533513653698193,-0.48840981383197357,0.301712419501161,-0.06754918026686058,0.1684828650024664,0.20477014606549004,0.22609007417552723,0.35424620037177856,0.19742105964295165,0.39272764023745965,-0.05373749404297346,-0.017445897853223306],[0.27328039515118774,-0.6353638280675583,-0.3205140214044634,0.8327388481977246,-0.5047610362334376,-0.04471314440384148,0.4349199381123624,-0.25747767080166334,0.1501025786373943,0.05812577609548991,0.06859979937823703,0.06507299308981652,-0.3151832516790351,0.09853501951743432,-0.020527784679062917,0.1844984549465431,0.4176953527941961],[-0.20660581397811825,-0.4882650951519741,-0.31403513263818716,-0.311626865812034,-0.761196976755954,-0.5171644153706965,-0.05138801707722031,-0.8244277369851839,-0.422409900330547,0.219776990246536,0.12171546126671795,-0.5088425755895238,-0.32011692665311275,0.7604907411702396,-0.08256825641805053,0.42532149653380286,0.4514940522906999],[0.36733777281302976,-0.47681500410813304,-0.27851802276705145,0.9362379358574169,-0.2569430574378715,-0.07162432820401468,0.5414181385218128,0.06518516370406274,0.22833008970107876,0.1895657385619083,0.20147287234508077,0.14870514698084353,-0.7251414681029997,-0.12704973920947413,0.4120718825041405,0.26544893863301583,0.26122784656104486],[0.194882062033094,-0.5601685407016533,-0.13509265591969374,0.5008341542821722,-0.3976964503962761,-0.050305191338718656,0.41739462451771114,-0.4208997961200052,0.04469630471423711,0.2103987480463673,-0.22073636100969263,0.24762276497321645,-0.12138566691627758,0.3417616245004647,-0.15240631360773926,0.13846634672397526,0.49005882165288794]],"b1":[-0.045612945008058285,-0.18873627720469205,1.0705084694694138,0.4181085651462736,-0.13956477313200172,0.3682434008734491,0.4239749075214306,-0.10975174666680901,-0.10113997043328737,0.018113614742830644,0.4353859252236033,-0.051317107045799774,0.461494783698801,0.4514642541379426,0.2500738667736677,0.4358755287607169],"v":[-0.07597289010504522,0.06948752854032834,-1.799813635029933,-0.6511681945157823,1.6654911462002537,-0.4788628670660505,-0.6399148325462581,1.070211501603106,1.1673800960802827,0.1759540430534613,-0.5079739538153866,0.608009072786746,-0.8361194859279099,-1.505363823950037,-1.0105290045260684,-0.5651040457583998],"hidden":16,"speed":false,"no_back":true}';
  }
  var MlModel_instance;
  function MlModel_getInstance() {
    if (MlModel_instance == null)
      new MlModel();
    return MlModel_instance;
  }
  function get_NONE() {
    _init_properties_Recognizers_kt__kjj10j();
    return NONE;
  }
  var NONE;
  function GameInfo() {
  }
  function Cmd(dir, kind) {
    this.dir_1 = dir;
    this.kind_1 = kind;
  }
  protoOf(Cmd).toString = function () {
    return 'Cmd(dir=' + this.dir_1 + ', kind=' + this.kind_1 + ')';
  };
  protoOf(Cmd).hashCode = function () {
    var result = this.dir_1;
    result = imul(result, 31) + getStringHashCode(this.kind_1) | 0;
    return result;
  };
  protoOf(Cmd).equals = function (other) {
    if (this === other)
      return true;
    if (!(other instanceof Cmd))
      return false;
    var tmp0_other_with_cast = other instanceof Cmd ? other : THROW_CCE();
    if (!(this.dir_1 === tmp0_other_with_cast.dir_1))
      return false;
    if (!(this.kind_1 === tmp0_other_with_cast.kind_1))
      return false;
    return true;
  };
  function Recognizer() {
  }
  function TurnModel() {
  }
  function score($this, f) {
    var s = 0.0;
    var inductionVariable = 0;
    var last = $this.b1__1.length - 1 | 0;
    if (inductionVariable <= last)
      do {
        var u = inductionVariable;
        inductionVariable = inductionVariable + 1 | 0;
        var row = $this.w1__1[u];
        var z = 0.0;
        var inductionVariable_0 = 0;
        var last_0 = f.length - 1 | 0;
        if (inductionVariable_0 <= last_0)
          do {
            var i = inductionVariable_0;
            inductionVariable_0 = inductionVariable_0 + 1 | 0;
            z = z + row[i] * f[i];
          }
           while (inductionVariable_0 <= last_0);
        z = z + $this.b1__1[u];
        s = s + $this.v_1[u] * (z > 0.0 ? z : 0.0);
      }
       while (inductionVariable <= last);
    return s;
  }
  function MlpTurnModel(w1, b1, v, speed) {
    speed = speed === VOID ? false : speed;
    this.w1__1 = w1;
    this.b1__1 = b1;
    this.v_1 = v;
    this.speed_1 = speed;
    this.isSide_1 = Companion_getInstance_15().sideMask_tix6aq_k$(this.speed_1);
  }
  protoOf(MlpTurnModel).get_speed_iynfvi_k$ = function () {
    return this.speed_1;
  };
  protoOf(MlpTurnModel).best_k99raf_k$ = function (f, margin) {
    var r = score(this, f);
    // Inline function 'kotlin.collections.copyOf' call
    // Inline function 'kotlin.js.asDynamic' call
    var m = f.slice();
    var inductionVariable = 0;
    var last = m.length - 1 | 0;
    if (inductionVariable <= last)
      do {
        var i = inductionVariable;
        inductionVariable = inductionVariable + 1 | 0;
        if (this.isSide_1[i]) {
          m[i] = -m[i];
        }
      }
       while (inductionVariable <= last);
    var l = score(this, m);
    var a = 0;
    var best = margin;
    if (r > best) {
      a = 1;
      best = r;
    }
    if (l > best)
      a = 2;
    return a;
  };
  function Companion_14() {
    this.LEAN_FROM_1 = 0.36397023426620234;
    this.LEAN_TO_1 = 1.7320508075688772;
  }
  var Companion_instance_14;
  function Companion_getInstance_14() {
    return Companion_instance_14;
  }
  function Reading(settle, settleMs, leanDp, blinkMs, blinkDp, stubMs, stubNearDp, stubDp) {
    settle = settle === VOID ? 8.0 : settle;
    settleMs = settleMs === VOID ? new Long(100, 0) : settleMs;
    leanDp = leanDp === VOID ? 20.0 : leanDp;
    blinkMs = blinkMs === VOID ? new Long(55, 0) : blinkMs;
    blinkDp = blinkDp === VOID ? 60.0 : blinkDp;
    stubMs = stubMs === VOID ? new Long(120, 0) : stubMs;
    stubNearDp = stubNearDp === VOID ? 45.0 : stubNearDp;
    stubDp = stubDp === VOID ? 40.0 : stubDp;
    this.settle_1 = settle;
    this.settleMs_1 = settleMs;
    this.leanDp_1 = leanDp;
    this.blinkMs_1 = blinkMs;
    this.blinkDp_1 = blinkDp;
    this.stubMs_1 = stubMs;
    this.stubNearDp_1 = stubNearDp;
    this.stubDp_1 = stubDp;
  }
  function dirXd($this, d) {
    var tmp;
    Companion_getInstance_13();
    if (d === 1) {
      tmp = 1.0;
    } else {
      Companion_getInstance_13();
      if (d === 3) {
        tmp = -1.0;
      } else {
        tmp = 0.0;
      }
    }
    return tmp;
  }
  function dirYd($this, d) {
    var tmp;
    Companion_getInstance_13();
    if (d === 2) {
      tmp = 1.0;
    } else {
      Companion_getInstance_13();
      if (d === 0) {
        tmp = -1.0;
      } else {
        tmp = 0.0;
      }
    }
    return tmp;
  }
  function Stroke() {
    this.n_1 = 0;
    this.ts_1 = longArray(256);
    this.xs_1 = new Float64Array(256);
    this.ys_1 = new Float64Array(256);
    this.lt_1 = 0;
    this.fresh_1 = false;
  }
  protoOf(Stroke).add_w81zt9_k$ = function (t, x, y) {
    if (this.n_1 === this.ts_1.length) {
      this.ts_1 = copyOf(this.ts_1, imul(this.n_1, 2));
      this.xs_1 = copyOf_0(this.xs_1, imul(this.n_1, 2));
      this.ys_1 = copyOf_0(this.ys_1, imul(this.n_1, 2));
    }
    this.ts_1[this.n_1] = t;
    this.xs_1[this.n_1] = Math_instance.round_rfxvx2_k$(x * 10.0) / 10.0;
    this.ys_1[this.n_1] = Math_instance.round_rfxvx2_k$(y * 10.0) / 10.0;
    this.n_1 = this.n_1 + 1 | 0;
    this.fresh_1 = true;
  };
  protoOf(Stroke).firstAtOrAfter_hl4y8a_k$ = function (t, end) {
    var lo = 0;
    var hi = end;
    while (lo < hi) {
      var mid = (lo + hi | 0) >>> 1 | 0;
      if (this.ts_1[mid].compareTo_222nlo_k$(t) < 0)
        lo = mid + 1 | 0;
      else
        hi = mid;
    }
    return lo;
  };
  function continues($this, s, t, x, y) {
    var tmp0_elvis_lhs = $this.reading_1;
    var tmp;
    if (tmp0_elvis_lhs == null) {
      return false;
    } else {
      tmp = tmp0_elvis_lhs;
    }
    var r = tmp;
    var k = s.n_1 - 1 | 0;
    var gap = t.minus_eruey4_k$(s.ts_1[k]);
    var dx = Math_instance.round_rfxvx2_k$(x * 10.0) / 10.0 - s.xs_1[k];
    var dy = Math_instance.round_rfxvx2_k$(y * 10.0) / 10.0 - s.ys_1[k];
    var away = dx * dx + dy * dy;
    if (gap.compareTo_222nlo_k$(new Long(0, 0)) < 0)
      return false;
    if (gap.compareTo_222nlo_k$(r.blinkMs_1) <= 0 ? away <= r.blinkDp_1 * r.blinkDp_1 : false)
      return true;
    if ((gap.compareTo_222nlo_k$(r.stubMs_1) > 0 ? true : away > r.stubNearDp_1 * r.stubNearDp_1) ? true : s.lt_1 > 0)
      return false;
    var sx = s.xs_1[k] - s.xs_1[0];
    var sy = s.ys_1[k] - s.ys_1[0];
    return sx * sx + sy * sy < r.stubDp_1 * r.stubDp_1;
  }
  function read($this, r, s, k, h, f, g) {
    var since = s.ts_1[k].minus_eruey4_k$(s.ts_1[s.lt_1]);
    var margin = (s.lt_1 > 0 ? since.compareTo_222nlo_k$(r.settleMs_1) < 0 : false) ? r.settle_1 * (1.0 - since.toDouble_ygsx0s_k$() / r.settleMs_1.toDouble_ygsx0s_k$()) : 0.0;
    var a = $this.model_1.best_k99raf_k$(f, margin);
    var right = (h + 1 | 0) % 4 | 0;
    var left = (h + 3 | 0) % 4 | 0;
    if (a === 0 ? s.lt_1 === 0 : false) {
      var dx = s.xs_1[k] - s.xs_1[0];
      var dy = s.ys_1[k] - s.ys_1[0];
      var fwd = dx * dirXd(Companion_getInstance_15(), h) + dy * dirYd(Companion_getInstance_15(), h);
      var side = dy * dirXd(Companion_getInstance_15(), h) - dx * dirYd(Companion_getInstance_15(), h);
      var tmp;
      var tmp_0;
      var tmp_1;
      if (dx * dx + dy * dy >= r.leanDp_1 * r.leanDp_1) {
        // Inline function 'kotlin.math.abs' call
        tmp_1 = Math.abs(side) >= 0.36397023426620234 * fwd;
      } else {
        tmp_1 = false;
      }
      if (tmp_1) {
        // Inline function 'kotlin.math.abs' call
        tmp_0 = Math.abs(side) <= 1.7320508075688772 * fwd;
      } else {
        tmp_0 = false;
      }
      if (tmp_0) {
        tmp = g.room_7u410d_k$(side > 0.0 ? right : left) > 0;
      } else {
        tmp = false;
      }
      if (tmp) {
        a = side > 0.0 ? 1 : 2;
      }
    }
    if (!g.get_keepsTurns_g9nfht_k$() ? (a === 1 ? g.room_7u410d_k$(right) === 0 : false) ? true : a === 2 ? g.room_7u410d_k$(left) === 0 : false : false) {
      // Inline function 'kotlin.Long.minus' call
      var tmp$ret$2 = s.ts_1[k].minus_eruey4_k$(toLong(160));
      var j = s.firstAtOrAfter_hl4y8a_k$(tmp$ret$2, s.n_1);
      var dx_0 = s.xs_1[k] - s.xs_1[j];
      var dy_0 = s.ys_1[k] - s.ys_1[j];
      var back = -(dx_0 * dirXd(Companion_getInstance_15(), h) + dy_0 * dirYd(Companion_getInstance_15(), h));
      var side_0 = dy_0 * dirXd(Companion_getInstance_15(), h) - dx_0 * dirYd(Companion_getInstance_15(), h);
      var other = a === 1 ? left : right;
      var tmp_2;
      var tmp_3;
      var tmp_4;
      if (back > 0.0) {
        // Inline function 'kotlin.math.abs' call
        tmp_4 = Math.abs(side_0) <= 1.7320508075688772 * back;
      } else {
        tmp_4 = false;
      }
      if (tmp_4) {
        tmp_3 = g.room_7u410d_k$(other) > 0;
      } else {
        tmp_3 = false;
      }
      if (tmp_3) {
        tmp_2 = 3 - a | 0;
      } else {
        tmp_2 = 0;
      }
      a = tmp_2;
    }
    return a;
  }
  function features($this, s, k, h) {
    var f = new Float64Array($this.nf_1);
    var fx = dirXd(Companion_getInstance_15(), h);
    var fy = dirYd(Companion_getInstance_15(), h);
    var rx = -fy;
    var ry = fx;
    var t = s.ts_1[k];
    var x = s.xs_1[k];
    var y = s.ys_1[k];
    var i = 0;
    var j40 = k;
    var indexedObject = Companion_getInstance_15().WIN_MS_1;
    var inductionVariable = 0;
    var last = indexedObject.length;
    while (inductionVariable < last) {
      var w = indexedObject[inductionVariable];
      inductionVariable = inductionVariable + 1 | 0;
      var j = s.firstAtOrAfter_hl4y8a_k$(t.minus_eruey4_k$(w), k + 1 | 0);
      if (w.equals(new Long(40, 0)))
        j40 = j;
      var dx = x - s.xs_1[j];
      var dy = y - s.ys_1[j];
      var side = (dx * rx + dy * ry) / 20.0;
      var tmp1 = i;
      i = tmp1 + 1 | 0;
      f[tmp1] = (dx * fx + dy * fy) / 20.0;
      var tmp2 = i;
      i = tmp2 + 1 | 0;
      f[tmp2] = side;
      var tmp3 = i;
      i = tmp3 + 1 | 0;
      // Inline function 'kotlin.math.abs' call
      f[tmp3] = Math.abs(side);
    }
    if ($this.model_1.get_speed_iynfvi_k$()) {
      var dt = t.minus_eruey4_k$(s.ts_1[j40]);
      var tmp4 = i;
      i = tmp4 + 1 | 0;
      var tmp;
      if (dt.compareTo_222nlo_k$(new Long(0, 0)) > 0) {
        // Inline function 'kotlin.math.hypot' call
        var x_0 = x - s.xs_1[j40];
        var y_0 = y - s.ys_1[j40];
        tmp = hypot(x_0, y_0) * 2.0 / dt.toDouble_ygsx0s_k$();
      } else {
        tmp = 0.0;
      }
      f[tmp4] = tmp;
    }
    var lt = s.lt_1;
    var dx_0 = x - s.xs_1[lt];
    var dy_0 = y - s.ys_1[lt];
    var side_0 = (dx_0 * rx + dy_0 * ry) / 40.0;
    var tmp5 = i;
    i = tmp5 + 1 | 0;
    // Inline function 'kotlin.Long.div' call
    // Inline function 'kotlin.comparisons.minOf' call
    var a = t.minus_eruey4_k$(s.ts_1[lt]);
    var b = new Long(400, 0);
    f[tmp5] = (a.compareTo_222nlo_k$(b) <= 0 ? a : b).toDouble_ygsx0s_k$() / 400.0;
    var tmp6 = i;
    i = tmp6 + 1 | 0;
    f[tmp6] = (dx_0 * fx + dy_0 * fy) / 40.0;
    var tmp7 = i;
    i = tmp7 + 1 | 0;
    f[tmp7] = side_0;
    var tmp8 = i;
    i = tmp8 + 1 | 0;
    // Inline function 'kotlin.math.abs' call
    f[tmp8] = Math.abs(side_0);
    f[i] = 1.0;
    return f;
  }
  function uTurnD($this, h, vx, vy, g) {
    var cross = dirXd(Companion_getInstance_15(), h) * vy - dirYd(Companion_getInstance_15(), h) * vx;
    var right = (h + 1 | 0) % 4 | 0;
    var left = (h + 3 | 0) % 4 | 0;
    var side = cross > 0.0 ? right : left;
    var other = cross > 0.0 ? left : right;
    var tmp;
    // Inline function 'kotlin.math.abs' call
    if (Math.abs(cross) < 3.0) {
      tmp = g.room_7u410d_k$(other) > g.room_7u410d_k$(side);
    } else {
      tmp = false;
    }
    if (tmp)
      side = other;
    if (g.room_7u410d_k$(side) === 0 ? g.room_7u410d_k$(other) > 0 : false)
      side = side === right ? left : right;
    return listOf_0([new Cmd(side, 'uturn'), new Cmd((h + 2 | 0) % 4 | 0, 'uturn')]);
  }
  function Companion_15() {
    Companion_instance_15 = this;
    var tmp = this;
    // Inline function 'kotlin.longArrayOf' call
    tmp.WIN_MS_1 = longArrayOf([new Long(40, 0), new Long(80, 0), new Long(160, 0), new Long(300, 0)]);
    this.NF_1 = 18;
  }
  protoOf(Companion_15).sideMask_tix6aq_k$ = function (speed) {
    var n = speed ? 18 : 17;
    // Inline function 'kotlin.also' call
    var this_0 = booleanArray(n);
    // Inline function 'kotlin.contracts.contract' call
    // Inline function 'com.davidsnake.game.Companion.sideMask.<anonymous>' call
    // Inline function 'kotlin.intArrayOf' call
    var indexedObject = new Int32Array([1, 4, 7, 10, n - 3 | 0]);
    var inductionVariable = 0;
    var last = indexedObject.length;
    while (inductionVariable < last) {
      var i = indexedObject[inductionVariable];
      inductionVariable = inductionVariable + 1 | 0;
      this_0[i] = true;
    }
    return this_0;
  };
  var Companion_instance_15;
  function Companion_getInstance_15() {
    if (Companion_instance_15 == null)
      new Companion_15();
    return Companion_instance_15;
  }
  function LearnedRecognizer(model, spec, reading) {
    Companion_getInstance_15();
    model = model === VOID ? MlModel_getInstance().MODEL_1 : model;
    var tmp;
    if (spec === VOID) {
      MlModel_getInstance();
      tmp = '{"name":"MNW1","type":"non-linear turn policy (one hidden layer) over finger movement only, without the back answer","recognizer":"LearnedRecognizer (app/src/main/java/com/davidsnake/game/Recognizers.kt); Python twin: tools/simlearn.py Policy + features","turn_mode":"STEP_SAFE","hold_uturn":true,"input":"the current stroke\'s finger samples (time ms; x, y in dp rounded to 0.1 dp, as logged) and David\'s heading (a queued turn counts)","decides":"once per game tick, just before it (the engine acts on a turn at the next tick), on the stroke\'s latest sample, if samples arrived since its last decision; a lifted or replaced stroke\'s last samples are decided at the next tick, and then a new stroke\'s samples wait one more tick","window_travel":"from the first sample at or after (t - window) to the latest sample t","features":["fwd40: finger travel along David\'s heading over the last 40 ms, per 20 dp","side40: finger travel to David\'s right over the last 40 ms, per 20 dp","|side40|: its size","fwd80: finger travel along David\'s heading over the last 80 ms, per 20 dp","side80: finger travel to David\'s right over the last 80 ms, per 20 dp","|side80|: its size","fwd160: finger travel along David\'s heading over the last 160 ms, per 20 dp","side160: finger travel to David\'s right over the last 160 ms, per 20 dp","|side160|: its size","fwd300: finger travel along David\'s heading over the last 300 ms, per 20 dp","side300: finger travel to David\'s right over the last 300 ms, per 20 dp","|side300|: its size","since: ms since the last-turn sample, at most 400, per 400","fwdSince: finger travel along the heading since the last-turn sample, per 40 dp","sideSince: finger travel to David\'s right since the last-turn sample, per 40 dp","|sideSince|: its size","bias: 1"],"side_features":[1,4,7,10,14],"scores":"none = 0; h(x) = relu(w1 x + b1); right = v . h(f); left = v . h(mirror(f)), mirror negating the side features; no back answer (a U-turn is two side turns); the highest wins, ties going to the first of none, right, left","commands":{"right":"turn to David\'s right (kind ml)","left":"turn to David\'s left (kind ml)"},"last_turn":"after a decision\'s commands run, if David\'s heading changed, the latest sample becomes the last-turn sample; it starts at the stroke\'s first sample","weights_sha256":"e380c79d8845c36e9c9cba2802556b970ab35eb41063849023ee03103c96c196","training":{"code":"tools/windowtable.py and tools/windowlearn.py at commit a2e0c30","command":"python3 tools/windowtable.py DavidSnake_InputLab_v1.10.63_2026-10-03_235821.txt DavidSnake_InputLab_v1.13.66_2026-10-04_003849.txt zDavidSnake_InputLab_v1.13.66_2026-10-08_130959.txt DavidSnake_Games_v1.15.72_2026-10-08_210016_12games.txt DavidSnake_Games_v1.15.73_2026-10-09_085006_24games.txt DavidSnake_Games_v1.15.73_2026-10-09_092805_15games.txt DavidSnake_Games_v1.15.73_2026-10-09_095916_29games.txt DavidSnake_Games_v1.15.87_2026-10-12_160745_55games.txt --out TABLE.pkl --delta 4 --alpha 0.9; python3 tools/windowlearn.py TABLE.pkl --hidden 16 --iters 600 --lr 0.01 --l2 0.0001 --init-seed 1 --holdout 0.3 --seed 1 --never-test DavidSnake_InputLab_v1.10.63_2026-10-03_235821.txt,DavidSnake_InputLab_v1.13.66_2026-10-04_003849.txt,zDavidSnake_InputLab_v1.13.66_2026-10-08_130959.txt --export","deterministic":"re-running the commands on the same files gives identical weights","data":[{"file":"DavidSnake_InputLab_v1.10.63_2026-10-03_235821.txt","sha256":"ce3aa1d5c28bedf8d648d86393db0dca7f748a77a3d70387f0f5be9f3e9d56c4","app":"1.10.63","session_start":"2026-10-03 23:58:21","games":19},{"file":"DavidSnake_InputLab_v1.13.66_2026-10-04_003849.txt","sha256":"ae2bfb32ae31e6054b597e117b891e2f597b109b0fcc0e400493b75e0dd8d3f6","app":"1.13.66","session_start":"2026-10-04 00:38:49","games":8},{"file":"zDavidSnake_InputLab_v1.13.66_2026-10-08_130959.txt","sha256":"2c987b86e9182b7f4304e059049130ab7447ed5c246efdd37456a8f075c9d15b","app":"1.13.66","session_start":"2026-10-08 13:09:59","games":14},{"file":"DavidSnake_Games_v1.15.72_2026-10-08_210016_12games.txt","sha256":"40b601854dd2b224fd71cfe854c059ecb5a2630dc7b2ff95caedc541a6aef6aa","app":"1.15.72","session_start":"2026-10-08 21:00:16","games":12},{"file":"DavidSnake_Games_v1.15.73_2026-10-09_085006_24games.txt","sha256":"d6d60de321b55200a0af6e9ed4df68f924e2d390dd0a2cf2070469c117224b53","app":"1.15.73","session_start":"2026-10-09 08:50:06","games":24},{"file":"DavidSnake_Games_v1.15.73_2026-10-09_092805_15games.txt","sha256":"4c5df9aa5674b8b6fb36aeea26d5f2c3ccac19b3ebc74e2aab6814501ea6535a","app":"1.15.73","session_start":"2026-10-09 09:28:05","games":15},{"file":"DavidSnake_Games_v1.15.73_2026-10-09_095916_29games.txt","sha256":"980ec6293a81d5a940f8762f19c4dafcbd9cf2a8bab2259b710ded22343a6437","app":"1.15.73","session_start":"2026-10-09 09:59:16","games":29},{"file":"DavidSnake_Games_v1.15.87_2026-10-12_160745_55games.txt","sha256":"634fcb3c12293d589aac32767aeb21aeff09f5b9eca78f15beb7e6253a154c39","app":"1.15.87","session_start":"2026-10-12 16:07:45","games":55}],"test_games":[{"file":"DavidSnake_Games_v1.15.72_2026-10-08_210016_12games.txt","game":6},{"file":"DavidSnake_Games_v1.15.72_2026-10-08_210016_12games.txt","game":7},{"file":"DavidSnake_Games_v1.15.72_2026-10-08_210016_12games.txt","game":8},{"file":"DavidSnake_Games_v1.15.72_2026-10-08_210016_12games.txt","game":9},{"file":"DavidSnake_Games_v1.15.72_2026-10-08_210016_12games.txt","game":10},{"file":"DavidSnake_Games_v1.15.72_2026-10-08_210016_12games.txt","game":11},{"file":"DavidSnake_Games_v1.15.73_2026-10-09_085006_24games.txt","game":15},{"file":"DavidSnake_Games_v1.15.73_2026-10-09_085006_24games.txt","game":18},{"file":"DavidSnake_Games_v1.15.73_2026-10-09_085006_24games.txt","game":19},{"file":"DavidSnake_Games_v1.15.73_2026-10-09_085006_24games.txt","game":20},{"file":"DavidSnake_Games_v1.15.73_2026-10-09_085006_24games.txt","game":21},{"file":"DavidSnake_Games_v1.15.73_2026-10-09_085006_24games.txt","game":22},{"file":"DavidSnake_Games_v1.15.73_2026-10-09_085006_24games.txt","game":23},{"file":"DavidSnake_Games_v1.15.73_2026-10-09_085006_24games.txt","game":32},{"file":"DavidSnake_Games_v1.15.73_2026-10-09_085006_24games.txt","game":33},{"file":"DavidSnake_Games_v1.15.73_2026-10-09_085006_24games.txt","game":34},{"file":"DavidSnake_Games_v1.15.73_2026-10-09_092805_15games.txt","game":40},{"file":"DavidSnake_Games_v1.15.73_2026-10-09_092805_15games.txt","game":42},{"file":"DavidSnake_Games_v1.15.73_2026-10-09_092805_15games.txt","game":44},{"file":"DavidSnake_Games_v1.15.73_2026-10-09_092805_15games.txt","game":46},{"file":"DavidSnake_Games_v1.15.73_2026-10-09_092805_15games.txt","game":47},{"file":"DavidSnake_Games_v1.15.73_2026-10-09_095916_29games.txt","game":53},{"file":"DavidSnake_Games_v1.15.73_2026-10-09_095916_29games.txt","game":60},{"file":"DavidSnake_Games_v1.15.73_2026-10-09_095916_29games.txt","game":61},{"file":"DavidSnake_Games_v1.15.73_2026-10-09_095916_29games.txt","game":67},{"file":"DavidSnake_Games_v1.15.73_2026-10-09_095916_29games.txt","game":69},{"file":"DavidSnake_Games_v1.15.73_2026-10-09_095916_29games.txt","game":73},{"file":"DavidSnake_Games_v1.15.73_2026-10-09_095916_29games.txt","game":77},{"file":"DavidSnake_Games_v1.15.73_2026-10-09_095916_29games.txt","game":79},{"file":"DavidSnake_Games_v1.15.87_2026-10-12_160745_55games.txt","game":81},{"file":"DavidSnake_Games_v1.15.87_2026-10-12_160745_55games.txt","game":82},{"file":"DavidSnake_Games_v1.15.87_2026-10-12_160745_55games.txt","game":85},{"file":"DavidSnake_Games_v1.15.87_2026-10-12_160745_55games.txt","game":86},{"file":"DavidSnake_Games_v1.15.87_2026-10-12_160745_55games.txt","game":89},{"file":"DavidSnake_Games_v1.15.87_2026-10-12_160745_55games.txt","game":91},{"file":"DavidSnake_Games_v1.15.87_2026-10-12_160745_55games.txt","game":94},{"file":"DavidSnake_Games_v1.15.87_2026-10-12_160745_55games.txt","game":95},{"file":"DavidSnake_Games_v1.15.87_2026-10-12_160745_55games.txt","game":97},{"file":"DavidSnake_Games_v1.15.87_2026-10-12_160745_55games.txt","game":100},{"file":"DavidSnake_Games_v1.15.87_2026-10-12_160745_55games.txt","game":102},{"file":"DavidSnake_Games_v1.15.87_2026-10-12_160745_55games.txt","game":106},{"file":"DavidSnake_Games_v1.15.87_2026-10-12_160745_55games.txt","game":112},{"file":"DavidSnake_Games_v1.15.87_2026-10-12_160745_55games.txt","game":113},{"file":"DavidSnake_Games_v1.15.87_2026-10-12_160745_55games.txt","game":119},{"file":"DavidSnake_Games_v1.15.87_2026-10-12_160745_55games.txt","game":120},{"file":"DavidSnake_Games_v1.15.87_2026-10-12_160745_55games.txt","game":122},{"file":"DavidSnake_Games_v1.15.87_2026-10-12_160745_55games.txt","game":124},{"file":"DavidSnake_Games_v1.15.87_2026-10-12_160745_55games.txt","game":129},{"file":"DavidSnake_Games_v1.15.87_2026-10-12_160745_55games.txt","game":130},{"file":"DavidSnake_Games_v1.15.87_2026-10-12_160745_55games.txt","game":131},{"file":"DavidSnake_Games_v1.15.87_2026-10-12_160745_55games.txt","game":132},{"file":"DavidSnake_Games_v1.15.87_2026-10-12_160745_55games.txt","game":133},{"file":"DavidSnake_Games_v1.15.87_2026-10-12_160745_55games.txt","game":134}],"method":"the window score alone (docs/window_training.md): every course of action in every window of the training games (no turn; a first turn at any decision tick, either way; then a second turn at any remaining decision tick, either way) is scored once with the Final score (the turns shifted together -4..4 ticks, 0.9 times the best shift plus 0.1 times the unshifted run); the model, read as a softmax policy over its three scores at each decision tick, has an expected Final score per window that is computed exactly over those courses, and Adam climbs its mean over the training windows from random initial weights. The model in the game is the argmax. Nothing is taken from the live game\'s turns","settings":{"delta":4,"alpha":0.9,"hidden":16,"fit_steps":600,"adam_lr":0.01,"l2":0.0001,"init_seed":1,"model":"mlp","no_back":true,"speed_input":false},"split":"the games listed in test_games were held out (not trained on): --holdout 0.3 --seed 1 --never-test DavidSnake_InputLab_v1.10.63_2026-10-03_235821.txt,DavidSnake_InputLab_v1.13.66_2026-10-04_003849.txt,zDavidSnake_InputLab_v1.13.66_2026-10-08_130959.txt in tools/simlearn.py split()","objective":{"windows":"one at every game tick in which the finger moved: its samples in the tick got 1 dp or more away from where it was at the end of the tick before (or from the touch-down); a resting finger, or none, starts nothing","input":"the finger samples of the first 250 ms from the window\'s start; then, if David turned, one more turn before his next regular step after the latest turn, which ends the input","run":"after the input David goes straight until he eats the harp or dies","harp":"+1 for eating the harp, whenever it happens (only the first); the run ends there","death":"-0.5 times exp(-(s - 1) / decay), s = steps from the window start to the death, decay by cause; a spear hitting David from the side (flying across the direction of his last step) costs nothing","death_decay_steps":{"hit the wall":1.0,"speared":3.7,"ran into the tail":1.0},"spears":"recorded throws aimed before the window started (throw tick <= start + 18)"},"result":"Trained on the window score alone (docs/window_training.md): tools/windowtable.py scored every course of action in every window of the 123 training games, tools/windowlearn.py climbed the mean expected Final score (tolerance 4, alpha 0.9) of the softmax policy from random weights (Adam, 600 iterations, the best of 3 starts by training score). Same 70/30 split as MNL1 (53 test games, played with ML-1). Per 1000 windows (every game tick with finger movement) on the test games: window score 308.4 (MNL1 304.4, ML-1 298.9; minus MNL1 +4.0, 90% range -1.0 to +8.7); Final score 385.5 (MNL1 379.2, ML-1 368.3; +6.3, +1.2 to +10.9). Training games: Final 402.4 (MNL1 394.4). Turns in 52% of the training windows (MNL1 50%). Still turns on the recorded lift-off flick that killed MNL1 (right-turn score +5.79; MNL1 +0.52, ML-1 -1.06). In the game from v1.20 (MNW2, its retraining under the later scoring rules, held v1.19)."},"w1":[[-0.0016161148615376638,0.010859674680790491,-0.03865730994232182,-0.004276963432838631,0.029108120438930258,-0.04744446696998053,-0.024453085570871835,-0.03343812395249788,-0.06732389903844269,-0.02081398435313071,-0.14903338560384907,-0.03410024016280584,-0.0029757207725044947,-0.0026702779985017995,-0.19406238464231595,-0.015700332885912608,-0.04292041790230369],[-0.05792822474560005,0.010547133642800376,-0.146990486441328,-0.0872849515792073,0.09093390976797619,0.0709647998703205,0.056958187084842814,-0.34962096888079164,-0.49183908972301005,-0.18780784379410906,0.06960814384494894,-0.12554683081009918,-0.07061175325349932,0.1112854215446167,-0.028764864448735383,-0.15500638114883616,0.11248955115756196],[-0.30888339983971835,-0.7179526625159935,-0.4962187556607462,-0.5311618279451814,-0.8563560936899984,-0.6566117141227152,-0.36181349651712175,-1.1871637427248152,-0.9313694802724001,0.08926547664034858,-0.3124960403049017,-0.48078422782791325,0.2513023971569243,0.44369469129579897,-0.21132829899601724,0.34267708678892933,1.105150107885577],[0.1850553916199531,-0.5180574424007202,-0.22756622039876992,0.5818498396323319,-0.5535704275028993,0.10977157231048427,0.29168284518961757,-0.43995932595155834,0.09968910154885884,0.1804543393387891,-0.05320222925777293,0.04984420828429329,-0.26865737749924146,0.22732252354752283,-0.18431659068257608,0.1768259357792337,0.5367886851606873],[-0.5315426671642904,1.033211098119442,0.7364841583349006,-1.412804401961238,0.5828066081788422,0.44946016598264293,-0.4359241078800554,0.5625705706900275,0.08356561490495955,0.2786872619061747,0.1386886693499302,0.14655415530635144,1.0147689740680528,0.20696075583883836,0.2098014248141808,-0.13566296226613936,-0.13281372636105301],[0.2407684363834041,-0.4598379431340282,-0.20251318808047286,0.48676812050746465,-0.32445794411247064,-0.002136118513390599,0.3259155122845598,-0.21363926598680202,0.07892070559384327,0.33352426641458627,-0.1780143867212644,0.14182841743686914,-0.20141467396408605,0.00875988122367216,0.04187154241197411,0.13050449657438057,0.4789081009160782],[0.2512676167638333,-0.42734639104632577,0.004001556186451122,0.46972642303085227,-0.5139294226127632,-0.17149863397697715,0.6249725274945921,-0.282508826179787,0.048612848996461164,0.197230486287992,-0.18052457089997484,0.3551801705800578,-0.1406089922230454,0.1541888257376884,-0.21172453704873484,0.23126789054030278,0.24303264898385138],[-0.35223520389237006,0.8757460205376102,0.4731324327781142,-0.9692885046221719,0.6318836589284499,0.4418922911187913,-0.3647384382326879,0.20169787638787953,0.15007717930284512,0.23886798734681855,0.07535216118399111,0.09902640405048647,0.6617104853868773,0.12381163048047607,0.28110833123011536,-0.06472541679567562,-0.11103077634415863],[-0.36617222696391344,0.7663121457294106,0.49260585502811255,-0.97091096506045,0.4539812385898527,0.30220307071531577,-0.31526979746028827,0.30136502606559173,0.014533341693568815,0.2483153575466227,0.03106746212912868,0.13180811965740158,0.7001742267547115,0.12445475117582135,0.28033825053597816,-0.07024040277682093,-0.10161072398759392],[-0.046071595014234606,0.0785550735451629,0.04156655529609753,-0.0813218387395654,0.04996364351591783,0.013805261640381646,-0.10077934523944515,0.0684681683716855,0.051442164399884575,-0.0463689761001542,0.08117985263192652,0.06116735937529376,0.09326213538127179,-0.10709885223022779,0.16033601858545862,0.02793494240451726,0.018132123288894644],[0.19581645060959235,-0.4620643286176155,-0.20583311523082312,0.4161621616665788,-0.543911738526878,-0.026523792492747545,0.14620225014715746,-0.4063758996579726,0.11823391658800524,0.3303914774059385,-0.05505802778958038,0.12288087465158468,-0.216896301962084,0.39807813507034673,-0.09333685895696439,0.06529622872434601,0.3306171877722676],[-0.2284449584027747,0.36843348813854704,0.3344226309922133,-0.623219995808261,0.5592129346168632,0.3533513653698193,-0.48840981383197357,0.301712419501161,-0.06754918026686058,0.1684828650024664,0.20477014606549004,0.22609007417552723,0.35424620037177856,0.19742105964295165,0.39272764023745965,-0.05373749404297346,-0.017445897853223306],[0.27328039515118774,-0.6353638280675583,-0.3205140214044634,0.8327388481977246,-0.5047610362334376,-0.04471314440384148,0.4349199381123624,-0.25747767080166334,0.1501025786373943,0.05812577609548991,0.06859979937823703,0.06507299308981652,-0.3151832516790351,0.09853501951743432,-0.020527784679062917,0.1844984549465431,0.4176953527941961],[-0.20660581397811825,-0.4882650951519741,-0.31403513263818716,-0.311626865812034,-0.761196976755954,-0.5171644153706965,-0.05138801707722031,-0.8244277369851839,-0.422409900330547,0.219776990246536,0.12171546126671795,-0.5088425755895238,-0.32011692665311275,0.7604907411702396,-0.08256825641805053,0.42532149653380286,0.4514940522906999],[0.36733777281302976,-0.47681500410813304,-0.27851802276705145,0.9362379358574169,-0.2569430574378715,-0.07162432820401468,0.5414181385218128,0.06518516370406274,0.22833008970107876,0.1895657385619083,0.20147287234508077,0.14870514698084353,-0.7251414681029997,-0.12704973920947413,0.4120718825041405,0.26544893863301583,0.26122784656104486],[0.194882062033094,-0.5601685407016533,-0.13509265591969374,0.5008341542821722,-0.3976964503962761,-0.050305191338718656,0.41739462451771114,-0.4208997961200052,0.04469630471423711,0.2103987480463673,-0.22073636100969263,0.24762276497321645,-0.12138566691627758,0.3417616245004647,-0.15240631360773926,0.13846634672397526,0.49005882165288794]],"b1":[-0.045612945008058285,-0.18873627720469205,1.0705084694694138,0.4181085651462736,-0.13956477313200172,0.3682434008734491,0.4239749075214306,-0.10975174666680901,-0.10113997043328737,0.018113614742830644,0.4353859252236033,-0.051317107045799774,0.461494783698801,0.4514642541379426,0.2500738667736677,0.4358755287607169],"v":[-0.07597289010504522,0.06948752854032834,-1.799813635029933,-0.6511681945157823,1.6654911462002537,-0.4788628670660505,-0.6399148325462581,1.070211501603106,1.1673800960802827,0.1759540430534613,-0.5079739538153866,0.608009072786746,-0.8361194859279099,-1.505363823950037,-1.0105290045260684,-0.5651040457583998],"hidden":16,"speed":false,"no_back":true}';
    } else {
      tmp = spec;
    }
    spec = tmp;
    reading = reading === VOID ? null : reading;
    this.model_1 = model;
    this.spec_1 = spec;
    this.reading_1 = reading;
    this.nf_1 = this.model_1.get_speed_iynfvi_k$() ? 18 : 17;
    this.cur_1 = null;
    this.ended_1 = ArrayDeque_init_$Create$();
    this.lifted_1 = null;
    this.decided_1 = null;
    this.decidedH_1 = 0;
    this.decidedK_1 = 0;
    this.tickT_1 = new Long(0, 0);
  }
  protoOf(LearnedRecognizer).down_557bvy_k$ = function (t, x, y) {
    var tmp0_safe_receiver = this.cur_1;
    if (tmp0_safe_receiver == null)
      null;
    else {
      // Inline function 'kotlin.let' call
      // Inline function 'kotlin.contracts.contract' call
      var tmp;
      if (tmp0_safe_receiver.fresh_1) {
        this.ended_1.addLast_gaaijb_k$(tmp0_safe_receiver);
        tmp = Unit_instance;
      }
    }
    var before = this.lifted_1;
    this.lifted_1 = null;
    var tmp_0 = this;
    // Inline function 'kotlin.also' call
    var tmp_1;
    if (!(before == null) ? continues(this, before, t, x, y) : false) {
      this.ended_1.remove_cedx0m_k$(before);
      tmp_1 = before;
    } else {
      tmp_1 = new Stroke();
    }
    var this_0 = tmp_1;
    // Inline function 'kotlin.contracts.contract' call
    // Inline function 'com.davidsnake.game.LearnedRecognizer.down.<anonymous>' call
    this_0.add_w81zt9_k$(t, x, y);
    tmp_0.cur_1 = this_0;
  };
  protoOf(LearnedRecognizer).move_xj8g29_k$ = function (t, x, y, g) {
    var tmp0_safe_receiver = this.cur_1;
    if (tmp0_safe_receiver == null)
      null;
    else {
      tmp0_safe_receiver.add_w81zt9_k$(t, x, y);
    }
    return get_NONE();
  };
  protoOf(LearnedRecognizer).up_xzzehx_k$ = function (t, x, y, g) {
    var tmp0_safe_receiver = this.cur_1;
    if (tmp0_safe_receiver == null)
      null;
    else {
      // Inline function 'kotlin.let' call
      // Inline function 'kotlin.contracts.contract' call
      tmp0_safe_receiver.add_w81zt9_k$(t, x, y);
      this.ended_1.addLast_gaaijb_k$(tmp0_safe_receiver);
    }
    this.lifted_1 = this.cur_1;
    this.cur_1 = null;
    return get_NONE();
  };
  protoOf(LearnedRecognizer).tick_exdjcp_k$ = function (g) {
    this.decided_1 = null;
    var tmp0_elvis_lhs = this.ended_1.removeFirstOrNull_eges3a_k$();
    var tmp1_elvis_lhs = tmp0_elvis_lhs == null ? this.cur_1 : tmp0_elvis_lhs;
    var tmp;
    if (tmp1_elvis_lhs == null) {
      return get_NONE();
    } else {
      tmp = tmp1_elvis_lhs;
    }
    var s = tmp;
    if (!s.fresh_1)
      return get_NONE();
    s.fresh_1 = false;
    var k = s.n_1 - 1 | 0;
    var h = g.get_heading_ef28ex_k$();
    var f = features(this, s, k, h);
    var a = this.reading_1 == null ? this.model_1.best$default_985pos_k$(f) : read(this, this.reading_1, s, k, h, f, g);
    if (a === 0)
      return get_NONE();
    this.tickT_1 = s.ts_1[k];
    this.decided_1 = s;
    this.decidedH_1 = h;
    this.decidedK_1 = k;
    var tmp_0;
    switch (a) {
      case 1:
        tmp_0 = listOf(new Cmd((h + 1 | 0) % 4 | 0, 'ml'));
        break;
      case 2:
        tmp_0 = listOf(new Cmd((h + 3 | 0) % 4 | 0, 'ml'));
        break;
      default:
        var tmp_1;
        if (g.get_hasTail_cshnoh_k$()) {
          // Inline function 'kotlin.Long.minus' call
          var tmp$ret$0 = s.ts_1[k].minus_eruey4_k$(toLong(160));
          var j = s.firstAtOrAfter_hl4y8a_k$(tmp$ret$0, s.n_1);
          tmp_1 = uTurnD(this, h, s.xs_1[k] - s.xs_1[j], s.ys_1[k] - s.ys_1[j], g);
        } else {
          tmp_1 = listOf(new Cmd((h + 2 | 0) % 4 | 0, 'reverse'));
        }

        tmp_0 = tmp_1;
        break;
    }
    return tmp_0;
  };
  protoOf(LearnedRecognizer).ticked_c6qwug_k$ = function (g) {
    var tmp0_elvis_lhs = this.decided_1;
    var tmp;
    if (tmp0_elvis_lhs == null) {
      return Unit_instance;
    } else {
      tmp = tmp0_elvis_lhs;
    }
    var s = tmp;
    if (!(g.get_heading_ef28ex_k$() === this.decidedH_1))
      s.lt_1 = this.decidedK_1;
    this.decided_1 = null;
  };
  var properties_initialized_Recognizers_kt_kvzy3l;
  function _init_properties_Recognizers_kt__kjj10j() {
    if (!properties_initialized_Recognizers_kt_kvzy3l) {
      properties_initialized_Recognizers_kt_kvzy3l = true;
      NONE = emptyList();
    }
  }
  function Companion_16() {
    this.DT_1 = 0.005;
    this.EDGE_1 = 2.5;
  }
  var Companion_instance_16;
  function Companion_getInstance_16() {
    return Companion_instance_16;
  }
  function slideTo($this, tx, ty) {
    $this.goalX_1 = tx;
    $this.goalY_1 = ty;
    // Inline function 'kotlin.math.hypot' call
    var x = tx - $this.x_1;
    var y = ty - $this.y_1;
    var far = hypot(x, y);
    if (far < 0.01)
      return Unit_instance;
    var tmp = $this;
    // Inline function 'kotlin.math.max' call
    var tmp_0 = $this.g_1.how_1.get_6bo4tg_k$('time');
    // Inline function 'kotlin.math.sqrt' call
    var x_0 = far / 20;
    var tmp$ret$1 = Math.sqrt(x_0);
    var b = numberToInt(tmp_0 * coerceIn(tmp$ret$1, 0.5, 1.3) / 0.005);
    tmp.slideFor_1 = Math.max(1, b);
    $this.slideAt_1 = 0;
    curve($this, $this.cx_1, $this.x_1, $this.vx_1, $this.ax_1, tx, $this.slideFor_1 * 0.005);
    curve($this, $this.cy_1, $this.y_1, $this.vy_1, $this.ay_1, ty, $this.slideFor_1 * 0.005);
  }
  function curve($this, c, p0, v0, a0, p1, t) {
    var d = p1 - p0;
    c[0] = p0;
    c[1] = v0;
    c[2] = a0 / 2;
    c[3] = (20 * d - 12 * v0 * t - 3 * a0 * t * t) / (2 * t * t * t);
    c[4] = (-30 * d + 16 * v0 * t + 3 * a0 * t * t) / (2 * t * t * t * t);
    c[5] = (12 * d - 6 * v0 * t - a0 * t * t) / (2 * t * t * t * t * t);
  }
  function slideTick($this) {
    if ($this.get_sliding_xs73jv_k$()) {
      $this.slideAt_1 = $this.slideAt_1 + 1 | 0;
    }
    if (!$this.get_sliding_xs73jv_k$()) {
      $this.x_1 = $this.goalX_1;
      $this.y_1 = $this.goalY_1;
      $this.vx_1 = 0.0;
      $this.vy_1 = 0.0;
      $this.ax_1 = 0.0;
      $this.ay_1 = 0.0;
      return Unit_instance;
    }
    var t = $this.slideAt_1 * 0.005;
    $this.x_1 = slideTick$p(t, $this.cx_1);
    $this.y_1 = slideTick$p(t, $this.cy_1);
    $this.vx_1 = slideTick$v(t, $this.cx_1);
    $this.vy_1 = slideTick$v(t, $this.cy_1);
    $this.ax_1 = slideTick$a(t, $this.cx_1);
    $this.ay_1 = slideTick$a(t, $this.cy_1);
  }
  function choose($this) {
    var v = $this.g_1.views_1;
    var tmp;
    var containsUpper = v.get_size_woubt6_k$() - 1 | 0;
    var containsArg = $this.at_1;
    if (0 <= containsArg ? containsArg <= containsUpper : false) {
      tmp = v.get_c1px32_k$($this.at_1).has_b7tqee_k$($this.g_1.get_ox_kntnri_k$(), $this.g_1.get_oy_kntnrh_k$());
    } else {
      tmp = false;
    }
    if (tmp)
      return $this.at_1;
    var best = -1;
    var most = -1;
    var inductionVariable = 0;
    var last = v.get_size_woubt6_k$() - 1 | 0;
    if (inductionVariable <= last)
      $l$loop: do {
        var i = inductionVariable;
        inductionVariable = inductionVariable + 1 | 0;
        if (!v.get_c1px32_k$(i).has_b7tqee_k$($this.g_1.get_ox_kntnri_k$(), $this.g_1.get_oy_kntnrh_k$()))
          continue $l$loop;
        var n = 0;
        while (n < 12 ? v.get_c1px32_k$(i).has_b7tqee_k$($this.g_1.get_ox_kntnri_k$() + imul(dx($this.g_1.dir_1), n + 1 | 0) | 0, $this.g_1.get_oy_kntnrh_k$() + imul(dy($this.g_1.dir_1), n + 1 | 0) | 0) : false) {
          n = n + 1 | 0;
        }
        if (n > most) {
          most = n;
          best = i;
        }
      }
       while (inductionVariable <= last);
    return best;
  }
  function think($this) {
    var i = choose($this);
    if (i >= 0) {
      $this.at_1 = i;
      $this.toX_1 = $this.g_1.views_1.get_c1px32_k$(i).left_1;
      $this.toY_1 = $this.g_1.views_1.get_c1px32_k$(i).top_1;
      return Unit_instance;
    }
    $this.at_1 = -1;
    var inside = (($this.g_1.headX_1 > $this.goalX_1 + 2.5 ? $this.g_1.headX_1 < $this.goalX_1 + $this.g_1.viewW_1 - 2.5 : false) ? $this.g_1.headY_1 > $this.goalY_1 + 2.5 : false) ? $this.g_1.headY_1 < $this.goalY_1 + $this.g_1.viewH_1 - 2.5 : false;
    if (inside) {
      $this.toX_1 = $this.goalX_1;
      $this.toY_1 = $this.goalY_1;
      return Unit_instance;
    }
    $this.toX_1 = think$clamp($this.g_1.headX_1 - $this.g_1.viewW_1 / 2, $this.g_1.viewW_1, $this.g_1.map_1.w_1);
    $this.toY_1 = think$clamp($this.g_1.headY_1 - $this.g_1.viewH_1 / 2, $this.g_1.viewH_1, $this.g_1.map_1.h_1);
  }
  function holds($this, cx, cy, l, t) {
    return ((cx > l + 0.4 ? cx < l + $this.g_1.viewW_1 - 0.4 : false) ? cy > t + 0.4 : false) ? cy < t + $this.g_1.viewH_1 - 0.4 : false;
  }
  function slideTick$p(t, c) {
    return c[0] + t * (c[1] + t * (c[2] + t * (c[3] + t * (c[4] + t * c[5]))));
  }
  function slideTick$v(t, c) {
    return c[1] + t * (2 * c[2] + t * (3 * c[3] + t * (4 * c[4] + t * 5 * c[5])));
  }
  function slideTick$a(t, c) {
    return 2 * c[2] + t * (6 * c[3] + t * (12 * c[4] + t * 20 * c[5]));
  }
  function think$clamp(v, size, all) {
    var tmp;
    if (all <= size) {
      tmp = (all - size) / 2 - 0.5;
    } else {
      // Inline function 'kotlin.math.min' call
      var a = all - 0.5 - size;
      // Inline function 'kotlin.math.max' call
      var b = Math.max(-0.5, v);
      tmp = Math.min(a, b);
    }
    return tmp;
  }
  function Camera(g) {
    this.g_1 = g;
    this.x_1 = 0.0;
    this.y_1 = 0.0;
    this.prevX_1 = 0.0;
    this.prevY_1 = 0.0;
    this.vx_1 = 0.0;
    this.vy_1 = 0.0;
    this.ax_1 = 0.0;
    this.ay_1 = 0.0;
    this.shake_1 = 0.0;
    this.at_1 = -1;
    this.goalX_1 = 0.0;
    this.goalY_1 = 0.0;
    this.slideFor_1 = 0;
    this.slideAt_1 = 0;
    this.cx_1 = new Float64Array(6);
    this.cy_1 = new Float64Array(6);
    this.toX_1 = 0.0;
    this.toY_1 = 0.0;
  }
  protoOf(Camera).get_sliding_xs73jv_k$ = function () {
    return this.slideAt_1 < this.slideFor_1;
  };
  protoOf(Camera).get_waits_j0l4s5_k$ = function () {
    return this.get_sliding_xs73jv_k$() ? this.g_1.how_1.yes_xw0oj7_k$('wait') : false;
  };
  protoOf(Camera).jump_yhukim_k$ = function () {
    this.slideFor_1 = 0;
    this.slideAt_1 = 0;
    this.vx_1 = 0.0;
    this.vy_1 = 0.0;
    this.ax_1 = 0.0;
    this.ay_1 = 0.0;
    this.at_1 = -1;
    this.goalX_1 = -1.0E9;
    this.goalY_1 = -1.0E9;
    think(this);
    this.goalX_1 = this.toX_1;
    this.goalY_1 = this.toY_1;
    this.x_1 = this.goalX_1;
    this.y_1 = this.goalY_1;
    this.prevX_1 = this.x_1;
    this.prevY_1 = this.y_1;
  };
  protoOf(Camera).stand_3vo4c2_k$ = function (i) {
    this.slideFor_1 = 0;
    this.slideAt_1 = 0;
    this.x_1 = this.g_1.views_1.get_c1px32_k$(i).left_1;
    this.y_1 = this.g_1.views_1.get_c1px32_k$(i).top_1;
    this.goalX_1 = this.x_1;
    this.goalY_1 = this.y_1;
    this.prevX_1 = this.x_1;
    this.prevY_1 = this.y_1;
  };
  protoOf(Camera).tick_pmio1f_k$ = function () {
    this.prevX_1 = this.x_1;
    this.prevY_1 = this.y_1;
    var tmp = this;
    // Inline function 'kotlin.math.max' call
    var b = this.shake_1 - 0.006;
    tmp.shake_1 = Math.max(0.0, b);
    if (!this.get_waits_j0l4s5_k$()) {
      think(this);
      if (!(this.toX_1 === this.goalX_1) ? true : !(this.toY_1 === this.goalY_1)) {
        slideTo(this, this.toX_1, this.toY_1);
      }
    }
    slideTick(this);
  };
  protoOf(Camera).left_7c74x_k$ = function (f) {
    return this.prevX_1 + (this.x_1 - this.prevX_1) * f;
  };
  protoOf(Camera).top_ar4hin_k$ = function (f) {
    return this.prevY_1 + (this.y_1 - this.prevY_1) * f;
  };
  protoOf(Camera).holds_9j2f1o_k$ = function (cx, cy) {
    return holds(this, cx, cy, this.x_1, this.y_1) ? !this.get_sliding_xs73jv_k$() ? true : holds(this, cx, cy, this.goalX_1, this.goalY_1) : false;
  };
  protoOf(Camera).shows_yzbdm2_k$ = function (cx, cy) {
    var px = cx - this.goalX_1;
    var py = cy - this.goalY_1;
    return (this.holds_9j2f1o_k$(cx, cy) ? px < 0.76 * this.g_1.viewW_1 ? true : py < 0.6 * this.g_1.viewH_1 : false) ? py > 1.6 ? true : px > 6.5 ? px < this.g_1.viewW_1 - 4.5 : false : false;
  };
  function Gfx() {
  }
  var State_WAIT_instance;
  var State_PLAY_instance;
  var State_FALLEN_instance;
  var State_WON_instance;
  var State_OVER_instance;
  var State_entriesInitialized;
  function State_initEntries() {
    if (State_entriesInitialized)
      return Unit_instance;
    State_entriesInitialized = true;
    State_WAIT_instance = new State('WAIT', 0);
    State_PLAY_instance = new State('PLAY', 1);
    State_FALLEN_instance = new State('FALLEN', 2);
    State_WON_instance = new State('WON', 3);
    State_OVER_instance = new State('OVER', 4);
  }
  function Companion_17() {
    this.TICK_MS_1 = 5;
    this.STEP_1 = 36;
    this.SPEAR_1 = 9;
    this.AIM_1 = 63;
    this.THROW_1 = 90;
    this.LINGER_1 = 170;
    this.WANT_1 = 60;
    this.LATE_1 = 31;
    this.HURT_1 = 1;
    this.THINK_1 = 1600;
    this.SAFE_1 = 260;
    this.FALL_1 = 250;
    this.STAR_HOLD_1 = 2600;
    this.STONE_1 = 9;
    this.RELOAD_1 = 600;
    this.LONG_AGO_1 = -9999;
    this.DAZED_1 = 1600;
    this.EMERGE_1 = 36;
    this.CAP_1 = 2048;
    this.ROOMS_1 = 1000;
    this.PAST_1 = 2000;
    this.DEAF_1 = 90;
  }
  var Companion_instance_17;
  function Companion_getInstance_17() {
    return Companion_instance_17;
  }
  function State(name, ordinal) {
    Enum.call(this, name, ordinal);
  }
  function emit($this, kind, x, y, tag, n) {
    $this.events_1.add_utx5q5_k$(new Event(kind, x, y, tag, n));
  }
  function emit$default($this, kind, x, y, tag, n, $super) {
    tag = tag === VOID ? '' : tag;
    n = n === VOID ? 0 : n;
    return emit($this, kind, x, y, tag, n);
  }
  function id($this, x, y) {
    return imul(y, $this.map_1.w_1) + x | 0;
  }
  function channel($this, s) {
    // Inline function 'kotlin.collections.getOrPut' call
    var this_0 = $this.channels_1;
    var key = s.zone_1.name_1 + '/' + s.args_1.get_c1px32_k$(0);
    var value = this_0.get_wei43m_k$(key);
    var tmp;
    if (value == null) {
      // Inline function 'com.davidsnake.game.journey.JourneyGame.channel.<anonymous>' call
      var answer = new Channel(s.args_1.get_c1px32_k$(0));
      this_0.put_4fpzoq_k$(key, answer);
      tmp = answer;
    } else {
      tmp = value;
    }
    return tmp;
  }
  function addHarp($this, h) {
    $this.harps_1.add_utx5q5_k$(h);
    // Inline function 'kotlin.collections.set' call
    var this_0 = $this.harpAt_1;
    var key = id($this, h.x_1, h.y_1);
    this_0.put_4fpzoq_k$(key, h);
  }
  function addGate($this, g) {
    $this.gates_1.add_utx5q5_k$(g);
    var inductionVariable = g.y0__1;
    var last = g.y1__1;
    if (inductionVariable <= last)
      do {
        var y = inductionVariable;
        inductionVariable = inductionVariable + 1 | 0;
        var inductionVariable_0 = g.x0__1;
        var last_0 = g.x1__1;
        if (inductionVariable_0 <= last_0)
          do {
            var x = inductionVariable_0;
            inductionVariable_0 = inductionVariable_0 + 1 | 0;
            // Inline function 'kotlin.collections.set' call
            var this_0 = $this.gateAt_1;
            var key = id($this, x, y);
            this_0.put_4fpzoq_k$(key, g);
          }
           while (!(x === last_0));
      }
       while (!(y === last));
  }
  function addSea($this, s) {
    var sea = new SeaPath(channel($this, s), numberToInt(s.num_9cuaqa_k$('hold', 3.0) * 200), numberToInt(s.num_9cuaqa_k$('close', 0.22) * 200));
    var x0 = s.cx_aasb0d_k$(1);
    var y0 = s.cy_9yoela_k$(2);
    var x1 = s.cx_aasb0d_k$(3);
    var y1 = s.cy_9yoela_k$(4);
    var sx = s.cx_aasb0d_k$(5);
    var sy = s.cy_9yoela_k$(6);
    var seen = HashMap_init_$Create$();
    var q = ArrayDeque_init_$Create$();
    q.addLast_gaaijb_k$(id($this, sx, sy));
    // Inline function 'kotlin.collections.set' call
    var key = id($this, sx, sy);
    seen.put_4fpzoq_k$(key, 0);
    $l$loop: while (true) {
      // Inline function 'kotlin.collections.isNotEmpty' call
      if (!!q.isEmpty_y1axqb_k$()) {
        break $l$loop;
      }
      var c = q.removeFirst_58pi0k_k$();
      var cx = c % $this.map_1.w_1 | 0;
      var cy = c / $this.map_1.w_1 | 0;
      sea.cells_1.add_utx5q5_k$(c);
      // Inline function 'kotlin.collections.set' call
      var this_0 = sea.k_1;
      var value = ensureNotNull(seen.get_wei43m_k$(c));
      this_0.put_4fpzoq_k$(c, value);
      // Inline function 'kotlin.collections.set' call
      $this.seaAt_1.put_4fpzoq_k$(c, sea);
      var inductionVariable = 0;
      if (inductionVariable <= 3)
        $l$loop_1: do {
          var d = inductionVariable;
          inductionVariable = inductionVariable + 1 | 0;
          var nx = cx + dx(d) | 0;
          var ny = cy + dy(d) | 0;
          if ((!(x0 <= nx ? nx <= x1 : false) ? true : !(y0 <= ny ? ny <= y1 : false)) ? true : !($this.map_1.at_iibvv1_k$(nx, ny) === get_FLOOR()))
            continue $l$loop_1;
          var n = id($this, nx, ny);
          // Inline function 'kotlin.collections.contains' call
          // Inline function 'kotlin.collections.containsKey' call
          if ((isInterface(seen, Map_0) ? seen : THROW_CCE()).containsKey_aw81wo_k$(n))
            continue $l$loop_1;
          // Inline function 'kotlin.collections.set' call
          var value_0 = ensureNotNull(seen.get_wei43m_k$(c)) + 1 | 0;
          seen.put_4fpzoq_k$(n, value_0);
          q.addLast_gaaijb_k$(n);
        }
         while (inductionVariable <= 3);
    }
    sea.len_1 = max(sea.k_1.get_values_ksazhn_k$()) + 1 | 0;
    $this.seas_1.add_utx5q5_k$(sea);
  }
  function slope($this) {
    var tmp = 0;
    var tmp_0 = imul($this.map_1.w_1, $this.map_1.h_1);
    var tmp_1 = new Int32Array(tmp_0);
    while (tmp < tmp_0) {
      tmp_1[tmp] = -1;
      tmp = tmp + 1 | 0;
    }
    var d = tmp_1;
    if ($this.crownX_1 < 0)
      return d;
    var q = ArrayDeque_init_$Create$();
    q.addLast_gaaijb_k$(id($this, $this.crownX_1, $this.crownY_1));
    d[id($this, $this.crownX_1, $this.crownY_1)] = 0;
    $l$loop: while (true) {
      // Inline function 'kotlin.collections.isNotEmpty' call
      if (!!q.isEmpty_y1axqb_k$()) {
        break $l$loop;
      }
      var c = q.removeFirst_58pi0k_k$();
      var cx = c % $this.map_1.w_1 | 0;
      var cy = c / $this.map_1.w_1 | 0;
      var inductionVariable = 0;
      if (inductionVariable <= 3)
        $l$loop_1: do {
          var k = inductionVariable;
          inductionVariable = inductionVariable + 1 | 0;
          var nx = cx + dx(k) | 0;
          var ny = cy + dy(k) | 0;
          if (!$this.isPath_ypu627_k$(nx, ny))
            continue $l$loop_1;
          var n = id($this, nx, ny);
          if (d[n] >= 0)
            continue $l$loop_1;
          d[n] = d[c] + 1 | 0;
          q.addLast_gaaijb_k$(n);
        }
         while (inductionVariable <= 3);
      var tmp1_safe_receiver = $this.portalAt_1.get_wei43m_k$(c);
      if (tmp1_safe_receiver == null)
        null;
      else {
        // Inline function 'kotlin.let' call
        // Inline function 'kotlin.contracts.contract' call
        var n_0 = id($this, tmp1_safe_receiver.get_other_iwivon_k$().x_1, tmp1_safe_receiver.get_other_iwivon_k$().y_1);
        var tmp_2;
        if (d[n_0] < 0) {
          d[n_0] = d[c] + 1 | 0;
          q.addLast_gaaijb_k$(n_0);
          tmp_2 = Unit_instance;
        }
      }
    }
    return d;
  }
  function sheepOn($this, x, y) {
    var tmp$ret$1;
    $l$block: {
      // Inline function 'kotlin.collections.firstOrNull' call
      var tmp0_iterator = $this.sheep_1.iterator_jk1svi_k$();
      while (tmp0_iterator.hasNext_bitz1p_k$()) {
        var element = tmp0_iterator.next_20eer_k$();
        // Inline function 'com.davidsnake.game.journey.JourneyGame.sheepOn.<anonymous>' call
        if (element.x_1 === x ? element.y_1 === y : false) {
          tmp$ret$1 = element;
          break $l$block;
        }
      }
      tmp$ret$1 = null;
    }
    return tmp$ret$1;
  }
  function twinOn($this, x, y) {
    var tmp$ret$1;
    $l$block: {
      // Inline function 'kotlin.collections.firstOrNull' call
      var tmp0_iterator = $this.twins_1.iterator_jk1svi_k$();
      while (tmp0_iterator.hasNext_bitz1p_k$()) {
        var element = tmp0_iterator.next_20eer_k$();
        // Inline function 'com.davidsnake.game.journey.JourneyGame.twinOn.<anonymous>' call
        if ((element.x_1 === x ? element.y_1 === y : false) ? !element.gone_1 : false) {
          tmp$ret$1 = element;
          break $l$block;
        }
      }
      tmp$ret$1 = null;
    }
    return tmp$ret$1;
  }
  function pushable($this, s, d) {
    var x = s.x_1 + dx(d) | 0;
    var y = s.y_1 + dy(d) | 0;
    return ((((((s.hop_1 === 0 ? $this.open_68186_k$(x, y) : false) ? $this.gateAt_1.get_wei43m_k$(id($this, x, y)) == null : false) ? sheepOn($this, x, y) == null : false) ? twinOn($this, x, y) == null : false) ? $this.noteOn_6e3o7j_k$(x, y) < 0 : false) ? $this.portalAt_1.get_wei43m_k$(id($this, x, y)) == null : false) ? $this.bridgeAt_1.get_wei43m_k$(id($this, x, y)) == null : false;
  }
  function canEnter($this, x, y, d) {
    var tmp;
    if ($this.open_68186_k$(x, y) ? twinOn($this, x, y) == null : false) {
      var tmp0_safe_receiver = sheepOn($this, x, y);
      var tmp_0;
      if (tmp0_safe_receiver == null) {
        tmp_0 = null;
      } else {
        // Inline function 'kotlin.let' call
        // Inline function 'kotlin.contracts.contract' call
        // Inline function 'com.davidsnake.game.journey.JourneyGame.canEnter.<anonymous>' call
        tmp_0 = pushable($this, tmp0_safe_receiver, d);
      }
      var tmp1_elvis_lhs = tmp_0;
      tmp = tmp1_elvis_lhs == null ? true : tmp1_elvis_lhs;
    } else {
      tmp = false;
    }
    return tmp;
  }
  function push($this, x, y, jump) {
    var s = $this.trS_1[$this.last_1 & 2047];
    $this.last_1 = $this.last_1 + 1 | 0;
    var i = $this.last_1 & 2047;
    $this.trX_1[i] = x;
    $this.trY_1[i] = y;
    $this.trS_1[i] = jump ? s : s + 1 | 0;
  }
  function putDavid($this, x, y, d, n) {
    $this.lastBefore_1 = $this.last_1;
    $this.last_1 = $this.last_1 + 1 | 0;
    var i = $this.last_1 & 2047;
    $this.trX_1[i] = x;
    $this.trY_1[i] = y;
    $this.trS_1[i] = $this.trS_1[($this.last_1 - 1 | 0) & 2047] + 100 | 0;
    $this.base_1 = $this.last_1;
    $this.root_1 = $this.last_1;
    $this.prog_1 = 0;
    $this.dir_1 = d;
    $this.turnedAt_1 = -1;
    $this.notes_1 = n;
    $this.want_1.clear_j9egeb_k$();
    $this.fold_1 = -1;
    $this.offX_1 = 0.0;
    $this.offY_1 = 0.0;
    $this.headX_1 = x;
    $this.headY_1 = y;
    $this.headAng_1 = d * 90.0;
    $this.bodyS_1 = $this.trS_1[i];
    $this.prevHeadX_1 = $this.headX_1;
    $this.prevHeadY_1 = $this.headY_1;
    $this.prevHeadAng_1 = $this.headAng_1;
    $this.prevBodyS_1 = $this.bodyS_1;
    $this.still_1 = 0;
  }
  function knotted($this, x, y) {
    var n = $this.noteOn_6e3o7j_k$(x, y);
    if (n >= 0 ? ($this.now_1 - $this.knotAt_1 | 0) > 40 : false) {
      $this.knot_1 = n;
      $this.knotAt_1 = $this.now_1;
      emit$default($this, 'knot', x, y, VOID, n);
    }
  }
  function enter($this, x, y) {
    var tmp$ret$1;
    $l$block: {
      // Inline function 'kotlin.collections.firstOrNull' call
      var tmp0_iterator = $this.rooms_1.iterator_jk1svi_k$();
      while (tmp0_iterator.hasNext_bitz1p_k$()) {
        var element = tmp0_iterator.next_20eer_k$();
        // Inline function 'com.davidsnake.game.journey.JourneyGame.enter.<anonymous>' call
        if (element.has_b7tqee_k$(x, y) ? (imul(x - element.px_1 | 0, dx(element.dir_1)) + imul(y - element.py_1 | 0, dy(element.dir_1)) | 0) >= 0 : false) {
          tmp$ret$1 = element;
          break $l$block;
        }
      }
      tmp$ret$1 = null;
    }
    var tmp0_elvis_lhs = tmp$ret$1;
    var tmp;
    if (tmp0_elvis_lhs == null) {
      return Unit_instance;
    } else {
      tmp = tmp0_elvis_lhs;
    }
    var r = tmp;
    if (r === $this.room_1)
      return Unit_instance;
    $this.room_1 = r;
    var tmp1_iterator = $this.twins_1.iterator_jk1svi_k$();
    while (tmp1_iterator.hasNext_bitz1p_k$()) {
      var t = tmp1_iterator.next_20eer_k$();
      if (t.room_1 === r ? !t.gone_1 : false) {
        home($this, t);
        level($this, t);
        t.stand_7y88p2_k$();
      }
    }
    if (r.seen_1)
      return Unit_instance;
    r.seen_1 = true;
    if ($this.how_1.yes_xw0oj7_k$('look') ? $this.state_1.equals(State_PLAY_getInstance()) : false) {
      $this.looking_1 = true;
      $this.lookFor_1 = 0;
      $this.want_1.clear_j9egeb_k$();
      emit$default($this, 'look', x, y, r.name_1);
    }
  }
  function steer($this) {
    $l$loop_5: while (true) {
      // Inline function 'kotlin.collections.isNotEmpty' call
      if (!!$this.want_1.isEmpty_y1axqb_k$()) {
        break $l$loop_5;
      }
      var d = $this.want_1.get_c1px32_k$(0);
      if ((d === $this.dir_1 ? !($this.turnedAt_1 === $this.last_1) : false) ? true : $this.now_1 > $this.wantUntil_1) {
        $this.want_1.removeAt_6niowx_k$(0);
        $this.wantUntil_1 = $this.now_1 + 60 | 0;
        continue $l$loop_5;
      }
      var x = $this.get_ox_kntnri_k$();
      var y = $this.get_oy_kntnrh_k$();
      var aheadOpen = $this.prog_1 > 0 ? true : canEnter($this, x + dx($this.dir_1) | 0, y + dy($this.dir_1) | 0, $this.dir_1);
      if ($this.turnedAt_1 === $this.last_1 ? aheadOpen : false)
        return Unit_instance;
      var t = d;
      if (($this.want_1.get_size_woubt6_k$() === 2 ? $this.want_1.get_c1px32_k$(1) === (($this.dir_1 + 2 | 0) % 4 | 0) : false) ? !free($this, x, y, t) : false) {
        var o = (t + 2 | 0) % 4 | 0;
        if (free($this, x, y, o)) {
          t = o;
          $this.want_1.set_82063s_k$(0, o);
        }
      }
      if (free($this, x, y, t)) {
        bend($this, $this.last_1, t);
        continue $l$loop_5;
      }
      var beside = id($this, x + dx(t) | 0, y + dy(t) | 0);
      var tmp;
      if (!(t === (($this.dir_1 + 2 | 0) % 4 | 0)) ? $this.seaAt_1.get_wei43m_k$(id($this, x, y)) == null : false) {
        var tmp0_safe_receiver = $this.seaAt_1.get_wei43m_k$(beside);
        tmp = (tmp0_safe_receiver == null ? null : tmp0_safe_receiver.dry_7vgxn1_k$(beside)) === false;
      } else {
        tmp = false;
      }
      if (tmp) {
        bend($this, $this.last_1, t);
        continue $l$loop_5;
      }
      if ($this.base_1 === ($this.last_1 - 1 | 0)) {
        var k = $this.base_1 & 2047;
        if ((($this.prog_1 <= 31 ? !($this.turnedAt_1 === $this.base_1) : false) ? !($this.trS_1[$this.last_1 & 2047] === $this.trS_1[k]) : false) ? free($this, $this.trX_1[k], $this.trY_1[k], t) : false) {
          $this.last_1 = $this.base_1;
          bend($this, $this.last_1, t);
          continue $l$loop_5;
        }
      }
      var back = ($this.dir_1 + 2 | 0) % 4 | 0;
      if (!aheadOpen ? stuck($this, x, y) : false) {
        if (!(t === back) ? canEnter($this, x + dx(t) | 0, y + dy(t) | 0, t) : false) {
          bend($this, $this.last_1, t);
          continue $l$loop_5;
        }
        var tmp_0;
        if (last($this.want_1) === back ? canEnter($this, x + dx(back) | 0, y + dy(back) | 0, back) : false) {
          var tmp$ret$1;
          $l$block_0: {
            // Inline function 'kotlin.collections.none' call
            var this_0 = step(numberRangeToNumber(1, 3), 2);
            var tmp_1;
            if (isInterface(this_0, Collection)) {
              tmp_1 = this_0.isEmpty_y1axqb_k$();
            } else {
              tmp_1 = false;
            }
            if (tmp_1) {
              tmp$ret$1 = true;
              break $l$block_0;
            }
            var tmp0_iterator = this_0.iterator_jk1svi_k$();
            while (tmp0_iterator.hasNext_bitz1p_k$()) {
              var element = tmp0_iterator.next_20eer_k$();
              // Inline function 'com.davidsnake.game.journey.JourneyGame.steer.<anonymous>' call
              var o_0 = ($this.dir_1 + element | 0) % 4 | 0;
              if (canEnter($this, x + dx(o_0) | 0, y + dy(o_0) | 0, o_0)) {
                tmp$ret$1 = false;
                break $l$block_0;
              }
            }
            tmp$ret$1 = true;
          }
          tmp_0 = tmp$ret$1;
        } else {
          tmp_0 = false;
        }
        if (tmp_0) {
          while ($this.want_1.get_size_woubt6_k$() > 1) {
            $this.want_1.removeAt_6niowx_k$(0);
          }
          $this.fold_1 = $this.trS_1[$this.last_1 & 2047];
          bend($this, $this.last_1, back);
          continue $l$loop_5;
        }
      }
      return Unit_instance;
    }
  }
  function free($this, x, y, d) {
    var nx = x + dx(d) | 0;
    var ny = y + dy(d) | 0;
    if (!canEnter($this, nx, ny, d))
      return false;
    var n = $this.noteOn_6e3o7j_k$(nx, ny);
    return n < 0 ? true : n === ($this.notes_1 - 1 | 0) ? n > 0 : false;
  }
  function stuck($this, x, y) {
    var tmp$ret$0;
    $l$block_0: {
      // Inline function 'kotlin.collections.none' call
      var this_0 = numberRangeToNumber(0, 3);
      var tmp;
      if (isInterface(this_0, Collection)) {
        tmp = this_0.isEmpty_y1axqb_k$();
      } else {
        tmp = false;
      }
      if (tmp) {
        tmp$ret$0 = true;
        break $l$block_0;
      }
      var tmp0_iterator = this_0.iterator_jk1svi_k$();
      while (tmp0_iterator.hasNext_bitz1p_k$()) {
        var element = tmp0_iterator.next_20eer_k$();
        // Inline function 'com.davidsnake.game.journey.JourneyGame.stuck.<anonymous>' call
        if (free($this, x, y, element)) {
          tmp$ret$0 = false;
          break $l$block_0;
        }
      }
      tmp$ret$0 = true;
    }
    return tmp$ret$0;
  }
  function bend($this, at, d) {
    var k = at & 2047;
    if (at === $this.last_1 ? !($this.base_1 === $this.last_1) : false) {
      stepped($this, $this.dir_1);
    }
    $this.base_1 = at;
    $this.last_1 = at;
    $this.prog_1 = 0;
    $this.dir_1 = d;
    $this.turnedAt_1 = at;
    $this.offX_1 = $this.headX_1 - $this.trX_1[k];
    $this.offY_1 = $this.headY_1 - $this.trY_1[k];
    $this.want_1.removeAt_6niowx_k$(0);
    $this.wantUntil_1 = $this.now_1 + 60 | 0;
    emit$default($this, 'turn', $this.headX_1, $this.headY_1, VOID, d);
  }
  function stepped($this, d) {
    var tmp0_iterator = $this.twins_1.iterator_jk1svi_k$();
    while (tmp0_iterator.hasNext_bitz1p_k$()) {
      var t = tmp0_iterator.next_20eer_k$();
      if ((((!t.gone_1 ? !(t.room_1 == null) : false) ? t.room_1 === $this.room_1 : false) ? ensureNotNull(t.room_1).leaves_v7wzlo_k$($this.get_ox_kntnri_k$(), $this.get_oy_kntnrh_k$(), d) : false) ? !(t.x_1 === t.homeX_1) ? true : !(t.y_1 === t.homeY_1) : false) {
        home($this, t);
        emit$default($this, 'home', t.x_1, t.y_1);
      }
    }
    var tmp1_iterator = $this.twins_1.iterator_jk1svi_k$();
    while (tmp1_iterator.hasNext_bitz1p_k$()) {
      var t_0 = tmp1_iterator.next_20eer_k$();
      if (((!t_0.gone_1 ? !(t_0.room_1 == null) : false) ? t_0.room_1 === $this.room_1 : false) ? ensureNotNull(t_0.room_1).enters_gbvomb_k$($this.get_ox_kntnri_k$(), $this.get_oy_kntnrh_k$(), d) : false) {
        level($this, t_0);
      }
    }
    var tmp2_iterator = $this.twins_1.iterator_jk1svi_k$();
    $l$loop: while (tmp2_iterator.hasNext_bitz1p_k$()) {
      var t_1 = tmp2_iterator.next_20eer_k$();
      if (goesAlong($this, t_1, $this.get_ox_kntnri_k$(), $this.get_oy_kntnrh_k$(), d)) {
        t_1.dir_1 = t_1.way_5b8h3d_k$(d);
        if (!canGo($this, t_1, t_1.dir_1))
          continue $l$loop;
        t_1.x_1 = t_1.x_1 + dx(t_1.dir_1) | 0;
        t_1.y_1 = t_1.y_1 + dy(t_1.dir_1) | 0;
        press($this, t_1.x_1, t_1.y_1);
        shine($this, t_1.x_1, t_1.y_1);
      }
    }
  }
  function goesAlong($this, t, x, y, d) {
    return !t.gone_1 ? t.room_1 == null ? true : t.room_1 === $this.room_1 ? ensureNotNull(t.room_1).copies_f0jq79_k$(x, y, d) : false : false;
  }
  function canGo($this, t, d) {
    var x = t.x_1 + dx(d) | 0;
    var y = t.y_1 + dy(d) | 0;
    return ($this.open_68186_k$(x, y) ? sheepOn($this, x, y) == null : false) ? $this.portalAt_1.get_wei43m_k$(id($this, x, y)) == null : false;
  }
  function level($this, t) {
    var x = t.startX_g3ws66_k$($this.get_ox_kntnri_k$());
    var y = t.startY_frsvr3_k$($this.get_oy_kntnrh_k$());
    if (t.get_glass_irza6r_k$() ? $this.isPath_ypu627_k$(x, y) : false) {
      t.x_1 = x;
      t.y_1 = y;
    }
  }
  function along($this) {
    var k = $this.base_1 & 2047;
    var going = $this.state_1.equals(State_PLAY_getInstance()) ? $this.prog_1 > 0 : false;
    var tmp0_iterator = $this.twins_1.iterator_jk1svi_k$();
    $l$loop: while (tmp0_iterator.hasNext_bitz1p_k$()) {
      var t = tmp0_iterator.next_20eer_k$();
      var d = t.way_5b8h3d_k$($this.dir_1);
      if (!going ? true : !goesAlong($this, t, $this.trX_1[k] + dx($this.dir_1) | 0, $this.trY_1[k] + dy($this.dir_1) | 0, $this.dir_1)) {
        t.glide_u5xj36_k$(d, 0.0, true);
        continue $l$loop;
      }
      t.dir_1 = d;
      t.glide_u5xj36_k$(d, $this.prog_1 / 36.0, canGo($this, t, d));
    }
  }
  function shine($this, x, y) {
    var tmp0_iterator = $this.suns_1.iterator_jk1svi_k$();
    while (tmp0_iterator.hasNext_bitz1p_k$()) {
      var a = tmp0_iterator.next_20eer_k$();
      if (a.has_b7tqee_k$(x, y)) {
        a.onAt_1 = $this.now_1;
        emit$default($this, 'sun', x, y, VOID, a.hold_1);
        $this.sunUntil_1 = $this.now_1 + a.hold_1 | 0;
      }
    }
  }
  function press($this, x, y) {
    var tmp0_elvis_lhs = $this.buttonAt_1.get_wei43m_k$(id($this, x, y));
    var tmp;
    if (tmp0_elvis_lhs == null) {
      return Unit_instance;
    } else {
      tmp = tmp0_elvis_lhs;
    }
    var b = tmp;
    var fx = x;
    var fy = y;
    if (!b.on_1) {
      b.on_1 = true;
      b.onAt_1 = $this.now_1;
      emit$default($this, 'button', fx, fy, b.ch_1.name_1);
    } else {
      if (b.get_runs_wotxg1_k$() ? ($this.now_1 - b.onAt_1 | 0) > 36 : false) {
        b.onAt_1 = $this.now_1;
        emit$default($this, 'button', fx, fy, b.ch_1.name_1);
      } else {
        var tmp$ret$0;
        $l$block_0: {
          // Inline function 'kotlin.collections.any' call
          var this_0 = $this.seas_1;
          var tmp_0;
          if (isInterface(this_0, Collection)) {
            tmp_0 = this_0.isEmpty_y1axqb_k$();
          } else {
            tmp_0 = false;
          }
          if (tmp_0) {
            tmp$ret$0 = false;
            break $l$block_0;
          }
          var tmp0_iterator = this_0.iterator_jk1svi_k$();
          while (tmp0_iterator.hasNext_bitz1p_k$()) {
            var element = tmp0_iterator.next_20eer_k$();
            // Inline function 'com.davidsnake.game.journey.JourneyGame.press.<anonymous>' call
            if (element.ch_1.sources_1.contains_aljjnj_k$(b) ? element.again_1j7vq8_k$() : false) {
              tmp$ret$0 = true;
              break $l$block_0;
            }
          }
          tmp$ret$0 = false;
        }
        if (tmp$ret$0) {
          emit$default($this, 'button', fx, fy, b.ch_1.name_1);
        }
      }
    }
  }
  function walk($this) {
    if ($this.now_1 < $this.emergeAt_1)
      return Unit_instance;
    steer($this);
    var nx = $this.trX_1[$this.base_1 & 2047] + dx($this.dir_1) | 0;
    var ny = $this.trY_1[$this.base_1 & 2047] + dy($this.dir_1) | 0;
    if ($this.prog_1 === 0) {
      if (!canEnter($this, nx, ny, $this.dir_1)) {
        var tmp1 = $this.still_1;
        $this.still_1 = tmp1 + 1 | 0;
        if (tmp1 === 0) {
          emit$default($this, 'stop', $this.headX_1, $this.headY_1);
          var tmp2_safe_receiver = sheepOn($this, nx, ny);
          if (tmp2_safe_receiver == null)
            null;
          else {
            // Inline function 'kotlin.let' call
            // Inline function 'kotlin.contracts.contract' call
            tmp2_safe_receiver.noAt_1 = $this.now_1;
            if (($this.now_1 - tmp2_safe_receiver.bleatAt_1 | 0) > 100) {
              tmp2_safe_receiver.bleatAt_1 = $this.now_1;
              emit$default($this, 'bleat', tmp2_safe_receiver.x_1, tmp2_safe_receiver.y_1);
            }
            knotted($this, tmp2_safe_receiver.x_1 + dx($this.dir_1) | 0, tmp2_safe_receiver.y_1 + dy($this.dir_1) | 0);
          }
        }
        if ((sheepOn($this, nx, ny) == null ? $this.seaAt_1.get_wei43m_k$(id($this, nx, ny)) == null : false) ? $this.still_1 > $this.how_1.get_6bo4tg_k$('grace') * 200 : false) {
          bump($this);
        }
        return Unit_instance;
      }
      var tmp3_safe_receiver = sheepOn($this, nx, ny);
      if (tmp3_safe_receiver == null)
        null;
      else {
        // Inline function 'kotlin.let' call
        // Inline function 'kotlin.contracts.contract' call
        shove($this, tmp3_safe_receiver, $this.dir_1);
      }
      $this.still_1 = 0;
    }
    $this.prog_1 = $this.prog_1 + 1 | 0;
    if ($this.base_1 === $this.last_1 ? imul($this.prog_1, 2) >= 36 : false) {
      push($this, nx, ny, false);
      arrive($this, nx, ny);
      if (!$this.state_1.equals(State_PLAY_getInstance()))
        return Unit_instance;
    }
    if ($this.prog_1 >= 36) {
      $this.prog_1 = 0;
      if (!($this.base_1 === $this.last_1)) {
        stepped($this, $this.dir_1);
      }
      $this.base_1 = $this.last_1;
      var p = $this.portalAt_1.get_wei43m_k$(id($this, $this.get_ox_kntnri_k$(), $this.get_oy_kntnrh_k$()));
      if (!(p == null) ? ($this.last_1 - 1 | 0) < $this.root_1 ? true : !($this.trS_1[($this.last_1 - 1 | 0) & 2047] === $this.trS_1[$this.last_1 & 2047]) : false) {
        emit$default($this, 'portal', p.x_1, p.y_1, p.color_1);
        push($this, p.get_other_iwivon_k$().x_1, p.get_other_iwivon_k$().y_1, true);
        $this.base_1 = $this.last_1;
        $this.offX_1 = 0.0;
        $this.offY_1 = 0.0;
        $this.headX_1 = p.get_other_iwivon_k$().x_1;
        $this.headY_1 = p.get_other_iwivon_k$().y_1;
        $this.prevHeadX_1 = $this.headX_1;
        $this.prevHeadY_1 = $this.headY_1;
        emit($this, 'portalOut', $this.headX_1, $this.headY_1, p.color_1, $this.dir_1);
        $this.emergeAt_1 = $this.now_1 + 36 | 0;
        var tmp = $this;
        // Inline function 'kotlin.math.max' call
        var a = $this.safeUntil_1;
        var b = $this.emergeAt_1 + 36 | 0;
        tmp.safeUntil_1 = Math.max(a, b);
        enter($this, $this.get_ox_kntnri_k$(), $this.get_oy_kntnrh_k$());
      }
    }
  }
  function shove($this, s, d) {
    s.px_1 = s.x_1;
    s.py_1 = s.y_1;
    s.x_1 = s.x_1 + dx(d) | 0;
    s.y_1 = s.y_1 + dy(d) | 0;
    s.hop_1 = 36;
    s.face_1 = d;
    s.alone_1 = 0;
    if (($this.now_1 - s.bleatAt_1 | 0) > 300) {
      s.bleatAt_1 = $this.now_1;
      emit$default($this, 'bleat', s.x_1, s.y_1);
    }
  }
  function runsRound($this, x, y, n) {
    var s0 = $this.trS_1[$this.last_1 & 2047];
    var i = $this.last_1 - 1 | 0;
    var jumped = false;
    while (i >= $this.root_1) {
      var k = i & 2047;
      var before = (i - 1 | 0) & 2047;
      var after = (i + 1 | 0) & 2047;
      if (($this.trX_1[k] === x ? $this.trY_1[k] === y : false) ? ((s0 - $this.trS_1[k] | 0) - 1 | 0) === n : false) {
        return jumped ? (i > $this.root_1 ? runsRound$his($this, before, k) : false) ? true : runsRound$his($this, k, after) : false;
      }
      if (i > $this.root_1 ? $this.trS_1[before] === $this.trS_1[k] : false)
        jumped = true;
      i = i - 1 | 0;
    }
    return false;
  }
  function arrive($this, x, y) {
    var fx = x;
    var fy = y;
    var n = $this.noteOn_6e3o7j_k$(x, y);
    if ($this.fold_1 >= 0 ? !(n === (imul(2, $this.trS_1[$this.last_1 & 2047] - $this.fold_1 | 0) - 1 | 0)) : false)
      $this.fold_1 = -1;
    if ((n >= 0 ? $this.fold_1 < 0 : false) ? !runsRound($this, x, y, n) : false) {
      scatter($this, n);
      emit$default($this, 'cut', fx, fy, VOID, n);
    }
    var h = $this.harpAt_1.get_wei43m_k$(id($this, x, y));
    if (!(h == null) ? !h.taken_1 : false) {
      h.taken_1 = true;
      h.takenAt_1 = $this.now_1;
      $this.notes_1 = $this.notes_1 + 1 | 0;
      $this.harpsTaken_1 = $this.harpsTaken_1 + 1 | 0;
      $this.grewAt_1 = $this.now_1;
      emit$default($this, 'harp', fx, fy, VOID, $this.harpsTaken_1);
      if (h.loose_1) {
        $this.harps_1.remove_cedx0m_k$(h);
        $this.harpAt_1.remove_gppy8k_k$(id($this, x, y));
      }
      if ($this.notes_1 >= $this.how_1.get_6bo4tg_k$('bank')) {
        bank($this);
      }
    }
    press($this, x, y);
    var tmp4_iterator = $this.slings_1.iterator_jk1svi_k$();
    while (tmp4_iterator.hasNext_bitz1p_k$()) {
      var a = tmp4_iterator.next_20eer_k$();
      if ((a.x_1 === x ? a.y_1 === y : false) ? a.empty_1 === 0 : false) {
        a.empty_1 = 600;
        a.usedAt_1 = $this.now_1;
        $this.stones_1.add_utx5q5_k$(new Stone(x, y, $this.dir_1));
        emit$default($this, 'sling', fx, fy, VOID, $this.dir_1);
      }
    }
    shine($this, x, y);
    circle($this, x, y);
    enter($this, x, y);
    var g0 = $this.goalAt_ichqze_k$($this.startX_1, $this.startY_1);
    if (g0 > 0) {
      // Inline function 'kotlin.let' call
      // Inline function 'kotlin.contracts.contract' call
      var it = $this.goalAt_ichqze_k$(x, y);
      var tmp;
      if (it >= 0) {
        var tmp_0 = $this;
        // Inline function 'kotlin.math.max' call
        var a_0 = $this.far_1;
        var b = 1 - it / g0;
        tmp_0.far_1 = Math.max(a_0, b);
        tmp = Unit_instance;
      }
    }
    var gate = $this.gateAt_1.get_wei43m_k$(id($this, x, y));
    var bridge = $this.bridgeAt_1.get_wei43m_k$(id($this, x, y));
    var tmp_1;
    var tmp_2;
    if (!((gate == null ? null : gate.ch_1) == null)) {
      tmp_2 = !gate.latched_1;
    } else {
      tmp_2 = false;
    }
    if (tmp_2) {
      tmp_1 = !gate.not_1;
    } else {
      tmp_1 = false;
    }
    if (tmp_1) {
      gate.latched_1 = true;
      gate.keptAt_1 = $this.now_1;
      settle($this, gate.ch_1);
      if (!gate.wall_1) {
        emit$default($this, 'kept', (gate.x0__1 + gate.x1__1 | 0) / 2.0, (gate.y0__1 + gate.y1__1 | 0) / 2.0, gate.ch_1.name_1);
      }
    }
    if (!(bridge == null) ? !bridge.latched_1 : false) {
      bridge.latched_1 = true;
      bridge.keptAt_1 = $this.now_1;
      settle($this, bridge.ch_1);
      emit$default($this, 'kept', (bridge.x0__1 + bridge.x1__1 | 0) / 2.0, (bridge.y0__1 + bridge.y1__1 | 0) / 2.0, bridge.ch_1.name_1);
    }
    var tmp6_iterator = $this.lamps_1.iterator_jk1svi_k$();
    while (tmp6_iterator.hasNext_bitz1p_k$()) {
      var l = tmp6_iterator.next_20eer_k$();
      var tmp_3;
      if (!l.lit_1 ? $this.map_1.zoneAt_6l0jg9_k$(x) === $this.map_1.zoneAt_6l0jg9_k$(l.x_1) : false) {
        var tmp_4;
        if ($this.map_1.zoneAt_6l0jg9_k$(x).x0__1 > 0 ? true : abs(l.x_1 - x | 0) <= 2 ? abs(l.y_1 - y | 0) <= 2 : false) {
          tmp_4 = true;
        } else {
          var containsUpper = $this.goalAt_ichqze_k$(l.x_1, l.y_1);
          var containsArg = $this.goalAt_ichqze_k$(x, y);
          tmp_4 = 0 <= containsArg ? containsArg < containsUpper : false;
        }
        tmp_3 = tmp_4;
      } else {
        tmp_3 = false;
      }
      if (tmp_3) {
        l.lit_1 = true;
        l.litAt_1 = $this.now_1;
        emit$default($this, 'lamp', l.x_1, l.y_1);
      }
    }
    var tmp7_iterator = $this.stars_1.iterator_jk1svi_k$();
    while (tmp7_iterator.hasNext_bitz1p_k$()) {
      var s = tmp7_iterator.next_20eer_k$();
      if ((s.x_1 === x ? s.y_1 === y : false) ? !(s.on_1 ? s.ch_1.get_on_kntnrs_k$() : false) : false) {
        if (!s.on_1) {
          emit$default($this, 'star', fx, fy, VOID, s.ch_1.get_lit_18j1ea_k$() + 1 | 0);
        }
        s.on_1 = true;
        s.onAt_1 = $this.now_1;
      }
    }
    if (!($this.seat_1 == null) ? abs(x - $this.crownX_1 | 0) <= 1 ? abs(y - $this.crownY_1 | 0) <= 1 : false : x === $this.crownX_1 ? y === $this.crownY_1 : false) {
      $this.state_1 = State_WON_getInstance();
      $this.wonAt_1 = $this.now_1;
      emit$default($this, 'crown', fx, fy);
    }
  }
  function settle($this, ch) {
    var passed = false;
    var tmp0_iterator = ch.sources_1.iterator_jk1svi_k$();
    $l$loop: while (tmp0_iterator.hasNext_bitz1p_k$()) {
      var b = tmp0_iterator.next_20eer_k$();
      var tmp;
      if (isInterface(b, Timed)) {
        tmp = !b.get_done_wokv63_k$();
      } else {
        tmp = false;
      }
      if (tmp) {
        var tmp_0;
        var tmp_1;
        var tmp$ret$0;
        $l$block_0: {
          // Inline function 'kotlin.collections.any' call
          var this_0 = $this.gates_1;
          var tmp_2;
          if (isInterface(this_0, Collection)) {
            tmp_2 = this_0.isEmpty_y1axqb_k$();
          } else {
            tmp_2 = false;
          }
          if (tmp_2) {
            tmp$ret$0 = false;
            break $l$block_0;
          }
          var tmp0_iterator_0 = this_0.iterator_jk1svi_k$();
          while (tmp0_iterator_0.hasNext_bitz1p_k$()) {
            var element = tmp0_iterator_0.next_20eer_k$();
            // Inline function 'com.davidsnake.game.journey.JourneyGame.settle.<anonymous>' call
            if ((!(element.ch_1 == null) ? element.ch_1.sources_1.contains_aljjnj_k$(b) : false) ? element.not_1 ? true : !element.latched_1 : false) {
              tmp$ret$0 = true;
              break $l$block_0;
            }
          }
          tmp$ret$0 = false;
        }
        if (tmp$ret$0) {
          tmp_1 = true;
        } else {
          var tmp$ret$2;
          $l$block_2: {
            // Inline function 'kotlin.collections.any' call
            var this_1 = $this.bridges_1;
            var tmp_3;
            if (isInterface(this_1, Collection)) {
              tmp_3 = this_1.isEmpty_y1axqb_k$();
            } else {
              tmp_3 = false;
            }
            if (tmp_3) {
              tmp$ret$2 = false;
              break $l$block_2;
            }
            var tmp0_iterator_1 = this_1.iterator_jk1svi_k$();
            while (tmp0_iterator_1.hasNext_bitz1p_k$()) {
              var element_0 = tmp0_iterator_1.next_20eer_k$();
              // Inline function 'com.davidsnake.game.journey.JourneyGame.settle.<anonymous>' call
              if (element_0.ch_1.sources_1.contains_aljjnj_k$(b) ? !element_0.latched_1 : false) {
                tmp$ret$2 = true;
                break $l$block_2;
              }
            }
            tmp$ret$2 = false;
          }
          tmp_1 = tmp$ret$2;
        }
        if (tmp_1) {
          tmp_0 = true;
        } else {
          var tmp$ret$4;
          $l$block_4: {
            // Inline function 'kotlin.collections.any' call
            var this_2 = $this.seas_1;
            var tmp_4;
            if (isInterface(this_2, Collection)) {
              tmp_4 = this_2.isEmpty_y1axqb_k$();
            } else {
              tmp_4 = false;
            }
            if (tmp_4) {
              tmp$ret$4 = false;
              break $l$block_4;
            }
            var tmp0_iterator_2 = this_2.iterator_jk1svi_k$();
            while (tmp0_iterator_2.hasNext_bitz1p_k$()) {
              var element_1 = tmp0_iterator_2.next_20eer_k$();
              // Inline function 'com.davidsnake.game.journey.JourneyGame.settle.<anonymous>' call
              if (element_1.ch_1.sources_1.contains_aljjnj_k$(b)) {
                tmp$ret$4 = true;
                break $l$block_4;
              }
            }
            tmp$ret$4 = false;
          }
          tmp_0 = tmp$ret$4;
        }
        if (tmp_0)
          continue $l$loop;
        b.set_done_oww6fe_k$(true);
        b.set_on_c8rrsp_k$(true);
        if (b.get_hold_wonf2g_k$() > 0)
          passed = true;
      }
    }
    if (passed ? $this.state_1.equals(State_PLAY_getInstance()) : false) {
      emit$default($this, 'passed', $this.headX_1, $this.headY_1, ch.name_1);
    }
  }
  function bank($this) {
    // Inline function 'kotlin.math.min' call
    var a = $this.notes_1;
    var b = numberToInt($this.how_1.get_6bo4tg_k$('keep'));
    var left = Math.min(a, b);
    var n = $this.notes_1 - left | 0;
    if (n <= 0)
      return Unit_instance;
    var p = new Float64Array(3);
    var inductionVariable = $this.notes_1 - 1 | 0;
    if (left <= inductionVariable)
      do {
        var i = inductionVariable;
        inductionVariable = inductionVariable + -1 | 0;
        $this.wayPoint_khzyg2_k$($this.bodyS_1 - (i + 1 | 0), p);
        emit$default($this, 'noteBank', p[0], p[1], VOID, ($this.notes_1 - 1 | 0) - i | 0);
      }
       while (!(i === left));
    $this.notes_1 = left;
    $this.score_1 = $this.score_1 + n | 0;
    $this.bankedAt_1 = $this.now_1;
    emit$default($this, 'bank', $this.headX_1, $this.headY_1, VOID, n);
  }
  function circle($this, x, y) {
    var tmp0_iterator = $this.laps_1.iterator_jk1svi_k$();
    $l$loop_2: while (tmp0_iterator.hasNext_bitz1p_k$()) {
      var l = tmp0_iterator.next_20eer_k$();
      if (!l.on_1) {
        if (l.line_1 >= 0) {
          var tmp$ret$1;
          $l$block: {
            // Inline function 'kotlin.collections.lastOrNull' call
            var this_0 = $this.rooms_1;
            var iterator = this_0.listIterator_70e65o_k$(this_0.get_size_woubt6_k$());
            while (iterator.hasPrevious_qh0629_k$()) {
              var element = iterator.previous_l2dfd5_k$();
              // Inline function 'com.davidsnake.game.journey.JourneyGame.circle.<anonymous>' call
              if (element.has_b7tqee_k$(l.x0__1, l.y0__1)) {
                tmp$ret$1 = element;
                break $l$block;
              }
            }
            tmp$ret$1 = null;
          }
          var r = tmp$ret$1;
          if ((r == null ? null : r.has_b7tqee_k$(x, y)) === false) {
            l.last_1 = 0;
            continue $l$loop_2;
          }
          if (l.last_1 === 0) {
            var tmp = l;
            var tmp3_elvis_lhs = r == null ? null : r.px_1;
            var tmp_0 = tmp3_elvis_lhs == null ? x : tmp3_elvis_lhs;
            var tmp5_elvis_lhs = r == null ? null : r.py_1;
            tmp.last_1 = l.before_xu1xhd_k$(tmp_0, tmp5_elvis_lhs == null ? y : tmp5_elvis_lhs);
          }
          var k = $this.last_1 - 1 | 0;
          var way = k < $this.root_1 ? 0 : l.crosses_mxhbla_k$($this.trX_1[k & 2047], $this.trY_1[k & 2047], x, y);
          if (!(way === 0)) {
            if (way === l.last_1) {
              blow($this, l);
            }
            l.last_1 = way;
          }
          continue $l$loop_2;
        }
        var from = l.turns_1 < 0.0 ? -l.done_1 | 0 : l.done_1;
        var tmp$ret$3;
        $l$block_0: {
          // Inline function 'kotlin.collections.lastOrNull' call
          var this_1 = $this.rooms_1;
          var iterator_0 = this_1.listIterator_70e65o_k$(this_1.get_size_woubt6_k$());
          while (iterator_0.hasPrevious_qh0629_k$()) {
            var element_0 = iterator_0.previous_l2dfd5_k$();
            // Inline function 'com.davidsnake.game.journey.JourneyGame.circle.<anonymous>' call
            if (element_0.has_b7tqee_k$(l.x0__1, l.y0__1)) {
              tmp$ret$3 = element_0;
              break $l$block_0;
            }
          }
          tmp$ret$3 = null;
        }
        var tmp6_safe_receiver = tmp$ret$3;
        if ((tmp6_safe_receiver == null ? null : tmp6_safe_receiver.has_b7tqee_k$(x, y)) === false) {
          l.turns_1 = from;
          continue $l$loop_2;
        }
        var k_0 = $this.last_1 - 1 | 0;
        if (k_0 < $this.root_1)
          continue $l$loop_2;
        // Inline function 'kotlin.math.atan2' call
        var y_0 = $this.trY_1[k_0 & 2047] - l.get_y_1mhr68_k$();
        var x_0 = $this.trX_1[k_0 & 2047] - l.get_x_1mhr67_k$();
        var was = Math.atan2(y_0, x_0);
        // Inline function 'kotlin.math.atan2' call
        var y_1 = y - l.get_y_1mhr68_k$();
        var x_1 = x - l.get_x_1mhr67_k$();
        var a = Math.atan2(y_1, x_1) - was;
        if (a > get_PI())
          a = a - 2 * get_PI();
        if (a < -get_PI())
          a = a + 2 * get_PI();
        l.turns_1 = l.turns_1 + a / (2 * get_PI());
        var part = l.turns_1 - from;
        // Inline function 'kotlin.math.abs' call
        if (Math.abs(part) + 0.02 >= 1.0) {
          blow($this, l);
          l.turns_1 = part > 0.0 ? part - 1 + l.done_1 : part + 1 - l.done_1;
        }
      }
    }
  }
  function blow($this, l) {
    l.done_1 = l.done_1 + 1 | 0;
    emit($this, 'lap', l.get_x_1mhr67_k$(), l.get_y_1mhr68_k$(), l.ch_1.name_1, l.done_1);
    if (l.done_1 >= l.need_1) {
      l.on_1 = true;
      l.onAt_1 = $this.now_1;
    }
  }
  function scatter($this, n) {
    var p = new Float64Array(3);
    var inductionVariable = n;
    var last = $this.notes_1;
    if (inductionVariable < last)
      do {
        var i = inductionVariable;
        inductionVariable = inductionVariable + 1 | 0;
        $this.wayPoint_khzyg2_k$($this.bodyS_1 - (i + 1 | 0), p);
        if (p[2] > 0.0) {
          emit$default($this, 'noteLost', p[0], p[1]);
        }
      }
       while (inductionVariable < last);
    $this.notes_1 = n;
  }
  function glide($this) {
    $this.prevHeadX_1 = $this.headX_1;
    $this.prevHeadY_1 = $this.headY_1;
    $this.prevHeadAng_1 = $this.headAng_1;
    $this.prevBodyS_1 = $this.bodyS_1;
    if (!$this.state_1.equals(State_PLAY_getInstance()))
      return Unit_instance;
    walk($this);
    var k = $this.base_1 & 2047;
    $this.offX_1 = $this.offX_1 * 0.89;
    $this.offY_1 = $this.offY_1 * 0.89;
    $this.headX_1 = $this.trX_1[k] + imul(dx($this.dir_1), $this.prog_1) / 36.0 + $this.offX_1;
    $this.headY_1 = $this.trY_1[k] + imul(dy($this.dir_1), $this.prog_1) / 36.0 + $this.offY_1;
    var s = $this.trS_1[k] + $this.prog_1 / 36.0;
    if ($this.bodyS_1 < s) {
      var tmp = $this;
      var tmp_0 = $this.bodyS_1;
      // Inline function 'kotlin.math.min' call
      var a = s - $this.bodyS_1;
      var b = 0.027777777777777776 + (s - $this.bodyS_1) * 0.08;
      tmp.bodyS_1 = tmp_0 + Math.min(a, b);
    }
    var da = ($this.dir_1 * 90.0 - $this.headAng_1) % 360.0;
    if (da > 180.0)
      da = da - 360.0;
    if (da < -180.0)
      da = da + 360.0;
    $this.headAng_1 = $this.headAng_1 + da * 0.13;
  }
  function hurt($this, from) {
    if ($this.now_1 < $this.safeUntil_1 ? true : !$this.state_1.equals(State_PLAY_getInstance()))
      return Unit_instance;
    $this.hits_1 = $this.hits_1 + 1 | 0;
    if ($this.notes_1 === 0)
      return fall($this, from);
    // Inline function 'kotlin.math.max' call
    var b = $this.notes_1 - 1 | 0;
    var tmp$ret$0 = Math.max(0, b);
    scatter($this, tmp$ret$0);
    $this.safeUntil_1 = $this.now_1 + 260 | 0;
    emit$default($this, 'hurt', $this.headX_1, $this.headY_1, VOID, from);
  }
  function bump($this) {
    var wall = $this.how_1.word_41z4k0_k$('wall');
    var tmp;
    var tmp_0;
    Companion_getInstance_22();
    if (wall === 3) {
      tmp_0 = true;
    } else {
      tmp_0 = $this.now_1 < $this.safeUntil_1;
    }
    if (tmp_0) {
      tmp = true;
    } else {
      tmp = !$this.state_1.equals(State_PLAY_getInstance());
    }
    if (tmp)
      return Unit_instance;
    $this.bumps_1 = $this.bumps_1 + 1 | 0;
    emit$default($this, 'bump', $this.headX_1 + 0.45 * dx($this.dir_1), $this.headY_1 + 0.45 * dy($this.dir_1), VOID, $this.notes_1);
    var tmp_1;
    if ($this.notes_1 === 0) {
      tmp_1 = true;
    } else {
      Companion_getInstance_22();
      tmp_1 = wall === 2;
    }
    if (tmp_1) {
      scatter($this, 0);
      return fall($this, $this.dir_1);
    }
    var tmp_2;
    Companion_getInstance_22();
    if (wall === 1) {
      tmp_2 = $this.notes_1 / 2 | 0;
    } else {
      tmp_2 = 0;
    }
    scatter($this, tmp_2);
    $this.safeUntil_1 = $this.now_1 + 260 | 0;
  }
  function fall($this, from) {
    $this.falls_1 = $this.falls_1 + 1 | 0;
    var tmp = $this;
    // Inline function 'kotlin.math.min' call
    var a = $this.score_1;
    var b = numberToInt($this.how_1.get_6bo4tg_k$('rise'));
    tmp.riseNotes_1 = Math.min(a, b);
    $this.lost_1 = $this.score_1 === 0 ? $this.harpRoom_1 == null : false;
    down($this);
    emit$default($this, 'fall', $this.headX_1, $this.headY_1, VOID, from);
  }
  function down($this) {
    $this.state_1 = State_FALLEN_getInstance();
    $this.fellAt_1 = $this.now_1;
    $this.ashore_1 = null;
    if ($this.looking_1) {
      $this.looking_1 = false;
      var tmp0_safe_receiver = $this.room_1;
      if (tmp0_safe_receiver != null)
        tmp0_safe_receiver.seen_1 = false;
    }
    $this.want_1.clear_j9egeb_k$();
  }
  function Shore(x, y, dir) {
    this.x_1 = x;
    this.y_1 = y;
    this.dir_1 = dir;
  }
  function shore($this, s) {
    var tmp0_safe_receiver = $this.room_1;
    var tmp;
    if (tmp0_safe_receiver == null) {
      tmp = null;
    } else {
      // Inline function 'kotlin.takeIf' call
      // Inline function 'kotlin.contracts.contract' call
      var tmp_0;
      // Inline function 'com.davidsnake.game.journey.JourneyGame.shore.<anonymous>' call
      if (tmp0_safe_receiver.has_b7tqee_k$($this.get_ox_kntnri_k$(), $this.get_oy_kntnrh_k$())) {
        tmp_0 = tmp0_safe_receiver;
      } else {
        tmp_0 = null;
      }
      tmp = tmp_0;
    }
    var tmp1_safe_receiver = tmp;
    if (tmp1_safe_receiver == null)
      null;
    else {
      // Inline function 'kotlin.let' call
      // Inline function 'kotlin.contracts.contract' call
      return new Shore(tmp1_safe_receiver.px_1, tmp1_safe_receiver.py_1, tmp1_safe_receiver.dir_1);
    }
    var i = $this.last_1;
    $l$loop: while (true) {
      var tmp_1;
      if (i > $this.root_1) {
        // Inline function 'kotlin.collections.contains' call
        var this_0 = s.k_1;
        // Inline function 'kotlin.collections.containsKey' call
        var key = id($this, $this.trX_1[i & 2047], $this.trY_1[i & 2047]);
        tmp_1 = (isInterface(this_0, Map_0) ? this_0 : THROW_CCE()).containsKey_aw81wo_k$(key);
      } else {
        tmp_1 = false;
      }
      if (!tmp_1) {
        break $l$loop;
      }
      i = i - 1 | 0;
    }
    // Inline function 'kotlin.math.max' call
    var a = $this.root_1;
    var b = i - 8 | 0;
    var far = Math.max(a, b);
    var a_0 = far & 2047;
    var b_0 = (far + 1 | 0) & 2047;
    var tmp$ret$7;
    $l$block: {
      // Inline function 'kotlin.collections.firstOrNull' call
      var tmp0_iterator = numberRangeToNumber(0, 3).iterator_jk1svi_k$();
      while (tmp0_iterator.hasNext_bitz1p_k$()) {
        var element = tmp0_iterator.next_20eer_k$();
        // Inline function 'com.davidsnake.game.journey.JourneyGame.shore.<anonymous>' call
        if (($this.trX_1[a_0] + dx(element) | 0) === $this.trX_1[b_0] ? ($this.trY_1[a_0] + dy(element) | 0) === $this.trY_1[b_0] : false) {
          tmp$ret$7 = element;
          break $l$block;
        }
      }
      tmp$ret$7 = null;
    }
    var tmp3_elvis_lhs = tmp$ret$7;
    var d = tmp3_elvis_lhs == null ? $this.dir_1 : tmp3_elvis_lhs;
    return new Shore($this.trX_1[a_0], $this.trY_1[a_0], d);
  }
  function getUp($this) {
    var back = $this.ashore_1;
    if (back == null ? $this.lost_1 : false) {
      $this.state_1 = State_OVER_getInstance();
      $this.overAt_1 = $this.now_1;
      emit$default($this, 'over', $this.headX_1, $this.headY_1, VOID, $this.score_1);
      return Unit_instance;
    }
    if (!(back == null)) {
      putDavid($this, back.x_1, back.y_1, back.dir_1, $this.riseNotes_1);
    } else {
      $this.score_1 = $this.score_1 - $this.riseNotes_1 | 0;
      var l = $this.get_lamp_wopoo1_k$();
      // Inline function 'kotlin.takeIf' call
      var this_0 = $this.room_1;
      // Inline function 'kotlin.contracts.contract' call
      var tmp;
      // Inline function 'com.davidsnake.game.journey.JourneyGame.getUp.<anonymous>' call
      if (($this.how_1.word_41z4k0_k$('again') === 1 ? !(this_0 == null) : false) ? $this.map_1.zoneAt_6l0jg9_k$(this_0.px_1) === $this.map_1.zoneAt_6l0jg9_k$($this.get_ox_kntnri_k$()) : false) {
        tmp = this_0;
      } else {
        tmp = null;
      }
      var r = tmp;
      if (!(r == null)) {
        putDavid($this, r.px_1, r.py_1, r.dir_1, $this.riseNotes_1);
        if ($this.goalAt_ichqze_k$(_get_fellX__hmmi14($this), _get_fellY__hmmi09($this)) > $this.goalAt_ichqze_k$(r.ex_1, r.ey_1)) {
          reset($this, JourneyGame$getUp$lambda(r));
        }
      } else {
        if (!(l == null)) {
          putDavid($this, l.x_1, l.y_1, l.dir_1, $this.riseNotes_1);
        } else {
          putDavid($this, $this.startX_1, $this.startY_1, $this.startDir_1, $this.riseNotes_1);
        }
        var z = $this.map_1.zoneAt_6l0jg9_k$($this.get_ox_kntnri_k$());
        $this.room_1 = null;
        reset($this, JourneyGame$getUp$lambda_0(z));
      }
      var g0 = $this.goalAt_ichqze_k$($this.startX_1, $this.startY_1);
      if (g0 > 0) {
        var tmp_0 = $this;
        // Inline function 'kotlin.math.max' call
        var b = 1 - $this.goalAt_ichqze_k$($this.get_ox_kntnri_k$(), $this.get_oy_kntnrh_k$()) / g0;
        tmp_0.far_1 = Math.max(0.0, b);
      }
    }
    $this.camera_1.jump_yhukim_k$();
    $this.upAt_1 = $this.now_1;
    $this.sauls_1.clear_j9egeb_k$();
    $this.spears_1.clear_j9egeb_k$();
    $this.stones_1.clear_j9egeb_k$();
    var tmp1_iterator = $this.towers_1.iterator_jk1svi_k$();
    while (tmp1_iterator.hasNext_bitz1p_k$()) {
      var t = tmp1_iterator.next_20eer_k$();
      t.saul_1 = null;
      t.wait_1 = 200;
      t.downUntil_1 = -1;
    }
    var tmp2_iterator = $this.seas_1.iterator_jk1svi_k$();
    while (tmp2_iterator.hasNext_bitz1p_k$()) {
      var s = tmp2_iterator.next_20eer_k$();
      if (s.t_1 >= 0) {
        resetSea($this, s);
      }
    }
    $this.attackWait_1 = 300;
    $this.safeUntil_1 = 0;
    $this.emergeAt_1 = 0;
    $this.sunUntil_1 = 0;
    $this.state_1 = State_WAIT_getInstance();
    emit$default($this, 'up', $this.headX_1, $this.headY_1, VOID, back == null ? $this.riseNotes_1 : 0);
  }
  function _get_fellX__hmmi14($this) {
    return $this.trX_1[$this.lastBefore_1 & 2047];
  }
  function _get_fellY__hmmi09($this) {
    return $this.trY_1[$this.lastBefore_1 & 2047];
  }
  function home($this, t) {
    t.x_1 = t.homeX_1;
    t.y_1 = t.homeY_1;
    t.dir_1 = t.homeDir_1;
    t.gone_1 = false;
  }
  function reset($this, there) {
    var tmp0_iterator = $this.get_timed_iz2xhq_k$().iterator_jk1svi_k$();
    while (tmp0_iterator.hasNext_bitz1p_k$()) {
      var b = tmp0_iterator.next_20eer_k$();
      if (there(b.get_x_1mhr67_k$(), b.get_y_1mhr68_k$())) {
        b.set_on_c8rrsp_k$(false);
        b.set_onAt_cc49zb_k$(-1);
        b.set_done_oww6fe_k$(false);
      }
    }
    var tmp1_iterator = $this.plates_1.iterator_jk1svi_k$();
    while (tmp1_iterator.hasNext_bitz1p_k$()) {
      var b_0 = tmp1_iterator.next_20eer_k$();
      if (there(b_0.x_1, b_0.y_1))
        b_0.on_1 = false;
    }
    var tmp2_iterator = $this.stars_1.iterator_jk1svi_k$();
    while (tmp2_iterator.hasNext_bitz1p_k$()) {
      var b_1 = tmp2_iterator.next_20eer_k$();
      if (there(b_1.x_1, b_1.y_1)) {
        b_1.on_1 = false;
        b_1.onAt_1 = -1;
      }
    }
    var tmp3_iterator = $this.laps_1.iterator_jk1svi_k$();
    while (tmp3_iterator.hasNext_bitz1p_k$()) {
      var l = tmp3_iterator.next_20eer_k$();
      if (there(l.x0__1, l.y0__1)) {
        l.on_1 = false;
        l.onAt_1 = -1;
        l.turns_1 = 0.0;
        l.done_1 = 0;
        l.last_1 = 0;
      }
    }
    var tmp4_iterator = $this.gates_1.iterator_jk1svi_k$();
    while (tmp4_iterator.hasNext_bitz1p_k$()) {
      var g = tmp4_iterator.next_20eer_k$();
      if (!(g.ch_1 == null) ? there(g.x0__1, g.y0__1) : false) {
        g.latched_1 = false;
        g.keptAt_1 = -1;
        g.target_1 = g.not_1;
        g.open_1 = g.not_1 ? 1.0 : 0.0;
      }
    }
    var tmp5_iterator = $this.bridges_1.iterator_jk1svi_k$();
    while (tmp5_iterator.hasNext_bitz1p_k$()) {
      var b_2 = tmp5_iterator.next_20eer_k$();
      if (there(b_2.x0__1, b_2.y0__1)) {
        b_2.latched_1 = false;
        b_2.keptAt_1 = -1;
        b_2.out_1 = 0.0;
      }
    }
    var tmp6_iterator = $this.sheep_1.iterator_jk1svi_k$();
    while (tmp6_iterator.hasNext_bitz1p_k$()) {
      var s = tmp6_iterator.next_20eer_k$();
      if (there(s.homeX_1, s.homeY_1)) {
        s.x_1 = s.homeX_1;
        s.y_1 = s.homeY_1;
        s.px_1 = s.x_1;
        s.py_1 = s.y_1;
        s.hop_1 = 0;
        s.alone_1 = 0;
      }
    }
    var tmp7_iterator = $this.twins_1.iterator_jk1svi_k$();
    while (tmp7_iterator.hasNext_bitz1p_k$()) {
      var t = tmp7_iterator.next_20eer_k$();
      if (there(t.homeX_1, t.homeY_1)) {
        home($this, t);
        t.stand_7y88p2_k$();
      }
    }
    var tmp8_iterator = $this.slings_1.iterator_jk1svi_k$();
    while (tmp8_iterator.hasNext_bitz1p_k$()) {
      var a = tmp8_iterator.next_20eer_k$();
      if (there(a.x_1, a.y_1))
        a.empty_1 = 0;
    }
    var tmp9_iterator = $this.towers_1.iterator_jk1svi_k$();
    while (tmp9_iterator.hasNext_bitz1p_k$()) {
      var a_0 = tmp9_iterator.next_20eer_k$();
      if (there(a_0.ax0__1, a_0.ay0__1)) {
        a_0.on_1 = false;
        a_0.onAt_1 = -1;
        a_0.hit_1 = 0;
        a_0.hitAt_1 = -9999;
      }
    }
    asTheyStand($this);
  }
  function pressed($this, p) {
    var tmp;
    var tmp_0;
    if (p.has_b7tqee_k$($this.get_ox_kntnri_k$(), $this.get_oy_kntnrh_k$())) {
      tmp_0 = true;
    } else {
      var tmp$ret$0;
      $l$block_0: {
        // Inline function 'kotlin.collections.any' call
        var this_0 = $this.sheep_1;
        var tmp_1;
        if (isInterface(this_0, Collection)) {
          tmp_1 = this_0.isEmpty_y1axqb_k$();
        } else {
          tmp_1 = false;
        }
        if (tmp_1) {
          tmp$ret$0 = false;
          break $l$block_0;
        }
        var tmp0_iterator = this_0.iterator_jk1svi_k$();
        while (tmp0_iterator.hasNext_bitz1p_k$()) {
          var element = tmp0_iterator.next_20eer_k$();
          // Inline function 'com.davidsnake.game.journey.JourneyGame.pressed.<anonymous>' call
          if (p.has_b7tqee_k$(element.x_1, element.y_1)) {
            tmp$ret$0 = true;
            break $l$block_0;
          }
        }
        tmp$ret$0 = false;
      }
      tmp_0 = tmp$ret$0;
    }
    if (tmp_0) {
      tmp = true;
    } else {
      var tmp$ret$2;
      $l$block_2: {
        // Inline function 'kotlin.collections.any' call
        var this_1 = $this.twins_1;
        var tmp_2;
        if (isInterface(this_1, Collection)) {
          tmp_2 = this_1.isEmpty_y1axqb_k$();
        } else {
          tmp_2 = false;
        }
        if (tmp_2) {
          tmp$ret$2 = false;
          break $l$block_2;
        }
        var tmp0_iterator_0 = this_1.iterator_jk1svi_k$();
        while (tmp0_iterator_0.hasNext_bitz1p_k$()) {
          var element_0 = tmp0_iterator_0.next_20eer_k$();
          // Inline function 'com.davidsnake.game.journey.JourneyGame.pressed.<anonymous>' call
          if (p.has_b7tqee_k$(element_0.x_1, element_0.y_1)) {
            tmp$ret$2 = true;
            break $l$block_2;
          }
        }
        tmp$ret$2 = false;
      }
      tmp = tmp$ret$2;
    }
    if (tmp)
      return true;
    var on = false;
    // Inline function 'com.davidsnake.game.journey.JourneyGame.each' call
    var inductionVariable = p.get_y_1mhr68_k$();
    var last = p.get_y1_kntnkv_k$();
    if (inductionVariable <= last)
      do {
        var y = inductionVariable;
        inductionVariable = inductionVariable + 1 | 0;
        var inductionVariable_0 = p.get_x_1mhr67_k$();
        var last_0 = p.get_x1_kntnlq_k$();
        if (inductionVariable_0 <= last_0)
          do {
            var x = inductionVariable_0;
            inductionVariable_0 = inductionVariable_0 + 1 | 0;
            // Inline function 'com.davidsnake.game.journey.JourneyGame.pressed.<anonymous>' call
            var c = id($this, x, y);
            if ($this.noteOn_6e3o7j_k$(c % $this.map_1.w_1 | 0, c / $this.map_1.w_1 | 0) >= 0)
              on = true;
          }
           while (!(x === last_0));
      }
       while (!(y === last));
    return on;
  }
  function asTheyStand($this) {
    var tmp0_iterator = $this.plates_1.iterator_jk1svi_k$();
    while (tmp0_iterator.hasNext_bitz1p_k$()) {
      var p = tmp0_iterator.next_20eer_k$();
      if (!p.on_1 ? pressed($this, p) : false) {
        p.on_1 = true;
        p.onAt_1 = -1;
      }
    }
    var tmp1_iterator = $this.gates_1.iterator_jk1svi_k$();
    while (tmp1_iterator.hasNext_bitz1p_k$()) {
      var g = tmp1_iterator.next_20eer_k$();
      if (g.need_1 === 0 ? !g.latched_1 : false) {
        g.target_1 = g.not_1 ? !ensureNotNull(g.ch_1).get_on_kntnrs_k$() : ensureNotNull(g.ch_1).get_on_kntnrs_k$();
        g.open_1 = g.target_1 ? 1.0 : 0.0;
      }
    }
    var tmp2_iterator = $this.bridges_1.iterator_jk1svi_k$();
    while (tmp2_iterator.hasNext_bitz1p_k$()) {
      var b = tmp2_iterator.next_20eer_k$();
      if (!b.latched_1 ? b.ch_1.get_on_kntnrs_k$() : false)
        b.out_1 = b.len_1;
    }
  }
  function busy($this, x, y) {
    if ($this.get_ox_kntnri_k$() === x ? $this.get_oy_kntnrh_k$() === y : false)
      return true;
    if ($this.prog_1 > 0) {
      var k = $this.base_1 & 2047;
      if ($this.trX_1[k] === x ? $this.trY_1[k] === y : false)
        return true;
      if (($this.trX_1[k] + dx($this.dir_1) | 0) === x ? ($this.trY_1[k] + dy($this.dir_1) | 0) === y : false)
        return true;
    }
    return ($this.noteOn_6e3o7j_k$(x, y) >= 0 ? true : !(sheepOn($this, x, y) == null)) ? true : !(twinOn($this, x, y) == null);
  }
  function thingsTick($this) {
    var tmp0_iterator = $this.plates_1.iterator_jk1svi_k$();
    while (tmp0_iterator.hasNext_bitz1p_k$()) {
      var p = tmp0_iterator.next_20eer_k$();
      var on = pressed($this, p);
      if (!(on === p.on_1)) {
        p.on_1 = on;
        if (on)
          p.onAt_1 = $this.now_1;
        emit$default($this, on ? 'plateOn' : 'plateOff', p.get_midX_woqhcp_k$(), p.get_midY_woqhcq_k$(), p.ch_1.name_1);
      }
    }
    var tmp1_iterator = $this.stars_1.iterator_jk1svi_k$();
    while (tmp1_iterator.hasNext_bitz1p_k$()) {
      var s = tmp1_iterator.next_20eer_k$();
      if (s.on_1 ? !s.ch_1.get_on_kntnrs_k$() : false) {
        if ($this.get_stopped_twbk0s_k$()) {
          s.onAt_1 = s.onAt_1 + 1 | 0;
        } else if (($this.now_1 - s.onAt_1 | 0) > 2600) {
          s.on_1 = false;
          emit$default($this, 'starOff', s.x_1, s.y_1);
        }
      }
    }
    var tmp4_iterator = $this.get_timed_iz2xhq_k$().iterator_jk1svi_k$();
    $l$loop: while (tmp4_iterator.hasNext_bitz1p_k$()) {
      var b = tmp4_iterator.next_20eer_k$();
      if (b.get_runs_wotxg1_k$()) {
        if ($this.get_stopped_twbk0s_k$()) {
          var tmp6 = b.get_onAt_woru7v_k$();
          b.set_onAt_cc49zb_k$(tmp6 + 1 | 0);
          continue $l$loop;
        }
        var left = $this.holdOf_312es9_k$(b) - ($this.now_1 - b.get_onAt_woru7v_k$() | 0) | 0;
        if (left <= 0) {
          b.set_on_c8rrsp_k$(false);
          emit$default($this, 'buttonUp', b.get_midX_woqhcp_k$(), b.get_midY_woqhcq_k$(), b.get_ch_knto2a_k$().name_1);
        } else if (left <= 600 ? (left % 100 | 0) === 0 : (left % 200 | 0) === 100) {
          emit($this, 'clock', b.get_midX_woqhcp_k$(), b.get_midY_woqhcq_k$(), b.get_ch_knto2a_k$().name_1, left / 100 | 0);
        }
      }
    }
    var tmp7_iterator = $this.gates_1.iterator_jk1svi_k$();
    while (tmp7_iterator.hasNext_bitz1p_k$()) {
      var g = tmp7_iterator.next_20eer_k$();
      gateTick($this, g);
    }
    var tmp8_iterator = $this.bridges_1.iterator_jk1svi_k$();
    while (tmp8_iterator.hasNext_bitz1p_k$()) {
      var b_0 = tmp8_iterator.next_20eer_k$();
      bridgeTick($this, b_0);
    }
    var tmp9_iterator = $this.sheep_1.iterator_jk1svi_k$();
    while (tmp9_iterator.hasNext_bitz1p_k$()) {
      var s_0 = tmp9_iterator.next_20eer_k$();
      sheepTick($this, s_0);
    }
    along($this);
    var tmp10_iterator = $this.slings_1.iterator_jk1svi_k$();
    while (tmp10_iterator.hasNext_bitz1p_k$()) {
      var a = tmp10_iterator.next_20eer_k$();
      if (a.empty_1 > 0) {
        a.empty_1 = a.empty_1 - 1 | 0;
      }
    }
    var tmp13_safe_receiver = $this.harpRoom_1;
    if (tmp13_safe_receiver == null)
      null;
    else {
      // Inline function 'kotlin.let' call
      // Inline function 'kotlin.contracts.contract' call
      harpRoomTick($this, tmp13_safe_receiver);
    }
    if (!$this.get_stopped_twbk0s_k$()) {
      var tmp14_iterator = $this.seas_1.iterator_jk1svi_k$();
      while (tmp14_iterator.hasNext_bitz1p_k$()) {
        var s_1 = tmp14_iterator.next_20eer_k$();
        seaTick($this, s_1);
      }
    }
  }
  function gateTick($this, g) {
    var gx = (g.x0__1 + g.x1__1 | 0) / 2.0;
    var gy = (g.y0__1 + g.y1__1 | 0) / 2.0;
    if (g.need_1 > 0) {
      if (g.latched_1)
        g.target_1 = true;
      else {
        var tmp;
        if (!($this.harpRoom_1 == null) ? g === $this.gates_1.get_c1px32_k$(0) : false) {
          tmp = true;
        } else {
          // Inline function 'kotlin.math.abs' call
          var x = $this.get_ox_kntnri_k$() - gx;
          var tmp_0 = Math.abs(x);
          // Inline function 'kotlin.math.abs' call
          var x_0 = $this.get_oy_kntnrh_k$() - gy;
          tmp = tmp_0 + Math.abs(x_0) < 9.0;
        }
        var near = tmp;
        var tmp_1;
        if (near) {
          // Inline function 'kotlin.math.min' call
          var a = $this.harpsTaken_1;
          var b = g.need_1;
          tmp_1 = Math.min(a, b);
        } else {
          tmp_1 = g.filled_1;
        }
        var f = tmp_1;
        if ((!(f === g.filled_1) ? ($this.now_1 - g.filledAt_1 | 0) > (f <= g.filled_1 ? 6 : g.need_1 > 6 ? 13 : 22) : false) ? f < g.filled_1 ? true : ($this.now_1 - $this.grewAt_1 | 0) > 46 : false) {
          g.filled_1 = g.filled_1 + (f > g.filled_1 ? 1 : -1) | 0;
          g.filledAt_1 = $this.now_1;
          if (f >= g.filled_1 ? f > 0 : false) {
            emit$default($this, 'socket', gx, gy, VOID, g.filled_1);
          }
        }
        if (g.filled_1 >= g.need_1 ? ($this.now_1 - g.filledAt_1 | 0) > 60 : false) {
          g.latched_1 = true;
          g.target_1 = true;
          emit$default($this, 'gateOpen', gx, gy, 'gold');
          if (g === $this.gates_1.get_c1px32_k$(0)) {
            var tmp1_safe_receiver = $this.harpRoom_1;
            if (tmp1_safe_receiver == null)
              null;
            else {
              // Inline function 'kotlin.let' call
              // Inline function 'kotlin.contracts.contract' call
              // Inline function 'kotlin.collections.filter' call
              // Inline function 'kotlin.collections.filterTo' call
              var this_0 = $this.harps_1;
              var destination = ArrayList_init_$Create$();
              var tmp0_iterator = this_0.iterator_jk1svi_k$();
              while (tmp0_iterator.hasNext_bitz1p_k$()) {
                var element = tmp0_iterator.next_20eer_k$();
                // Inline function 'com.davidsnake.game.journey.JourneyGame.gateTick.<anonymous>.<anonymous>' call
                var tmp_2;
                var tmp_3;
                var containsLower = tmp1_safe_receiver.x0__1;
                var containsUpper = tmp1_safe_receiver.x1__1;
                var containsArg = element.x_1;
                if (containsLower <= containsArg ? containsArg <= containsUpper : false) {
                  var containsLower_0 = tmp1_safe_receiver.y0__1;
                  var containsUpper_0 = tmp1_safe_receiver.y1__1;
                  var containsArg_0 = element.y_1;
                  tmp_3 = containsLower_0 <= containsArg_0 ? containsArg_0 <= containsUpper_0 : false;
                } else {
                  tmp_3 = false;
                }
                if (tmp_3) {
                  tmp_2 = !element.taken_1;
                } else {
                  tmp_2 = false;
                }
                if (tmp_2) {
                  destination.add_utx5q5_k$(element);
                }
              }
              var tmp0_iterator_0 = destination.iterator_jk1svi_k$();
              while (tmp0_iterator_0.hasNext_bitz1p_k$()) {
                var h = tmp0_iterator_0.next_20eer_k$();
                $this.harps_1.remove_cedx0m_k$(h);
                $this.harpAt_1.remove_gppy8k_k$(id($this, h.x_1, h.y_1));
              }
              $this.harpRoom_1 = null;
              $this.revealAt_1 = $this.now_1;
            }
          }
        }
      }
    } else {
      var on = g.not_1 ? !ensureNotNull(g.ch_1).get_on_kntnrs_k$() : ensureNotNull(g.ch_1).get_on_kntnrs_k$() ? true : g.latched_1;
      if (on ? !g.target_1 : false) {
        g.target_1 = true;
        emit$default($this, 'gateOpen', gx, gy, g.ch_1.name_1);
      }
      if (!on ? g.target_1 : false) {
        var free = true;
        var inductionVariable = g.y0__1;
        var last = g.y1__1;
        if (inductionVariable <= last)
          do {
            var y = inductionVariable;
            inductionVariable = inductionVariable + 1 | 0;
            var inductionVariable_0 = g.x0__1;
            var last_0 = g.x1__1;
            if (inductionVariable_0 <= last_0)
              do {
                var x_1 = inductionVariable_0;
                inductionVariable_0 = inductionVariable_0 + 1 | 0;
                if (busy($this, x_1, y))
                  free = false;
              }
               while (!(x_1 === last_0));
          }
           while (!(y === last));
        if (free) {
          g.target_1 = false;
          emit$default($this, 'gateShut', gx, gy, g.ch_1.name_1);
        }
      }
    }
    var tmp_4 = g;
    var tmp_5;
    if (g.target_1) {
      // Inline function 'kotlin.math.min' call
      var b_0 = g.open_1 + 0.01818181818181818;
      tmp_5 = Math.min(1.0, b_0);
    } else {
      // Inline function 'kotlin.math.max' call
      var b_1 = g.open_1 - 0.03333333333333333;
      tmp_5 = Math.max(0.0, b_1);
    }
    tmp_4.open_1 = tmp_5;
  }
  function bridgeTick($this, b) {
    if (b.ch_1.get_on_kntnrs_k$() ? true : b.latched_1) {
      if (b.out_1 < b.len_1) {
        var o = b.out_1;
        var tmp = b;
        // Inline function 'kotlin.math.min' call
        var a = b.len_1;
        var b_0 = b.out_1 + 0.0625;
        tmp.out_1 = Math.min(a, b_0);
        if (!(numberToInt(o) === numberToInt(b.out_1))) {
          emit($this, 'plank', (b.x0__1 + b.x1__1 | 0) / 2.0, (b.y0__1 + b.y1__1 | 0) / 2.0, b.ch_1.name_1, numberToInt(b.out_1));
        }
      }
    } else if (b.out_1 > 0.0) {
      // Inline function 'kotlin.math.max' call
      var b_1 = b.out_1 - 0.0625;
      var next = Math.max(0.0, b_1);
      var inductionVariable = b.y0__1;
      var last = b.y1__1;
      if (inductionVariable <= last)
        do {
          var y = inductionVariable;
          inductionVariable = inductionVariable + 1 | 0;
          var inductionVariable_0 = b.x0__1;
          var last_0 = b.x1__1;
          if (inductionVariable_0 <= last_0)
            do {
              var x = inductionVariable_0;
              inductionVariable_0 = inductionVariable_0 + 1 | 0;
              if (((b.row_adq2zq_k$(x, y) + 1 | 0) > next ? b.row_adq2zq_k$(x, y) < b.out_1 : false) ? busy($this, x, y) : false)
                return Unit_instance;
            }
             while (!(x === last_0));
        }
         while (!(y === last));
      b.out_1 = next;
    }
  }
  function sheepTick($this, s) {
    if (s.hop_1 > 0) {
      s.hop_1 = s.hop_1 - 1 | 0;
      if (s.hop_1 === 0) {
        s.px_1 = s.x_1;
        s.py_1 = s.y_1;
      }
      return Unit_instance;
    }
    var tmp$ret$0;
    $l$block_0: {
      // Inline function 'kotlin.collections.any' call
      var this_0 = $this.plates_1;
      var tmp;
      if (isInterface(this_0, Collection)) {
        tmp = this_0.isEmpty_y1axqb_k$();
      } else {
        tmp = false;
      }
      if (tmp) {
        tmp$ret$0 = false;
        break $l$block_0;
      }
      var tmp0_iterator = this_0.iterator_jk1svi_k$();
      while (tmp0_iterator.hasNext_bitz1p_k$()) {
        var element = tmp0_iterator.next_20eer_k$();
        // Inline function 'com.davidsnake.game.journey.JourneyGame.sheepTick.<anonymous>' call
        if (element.has_b7tqee_k$(s.x_1, s.y_1)) {
          tmp$ret$0 = true;
          break $l$block_0;
        }
      }
      tmp$ret$0 = false;
    }
    var onPlate = tmp$ret$0;
    var near = (abs($this.get_ox_kntnri_k$() - s.x_1 | 0) + abs($this.get_oy_kntnrh_k$() - s.y_1 | 0) | 0) < 4;
    if ((onPlate ? true : near) ? true : s.x_1 === s.homeX_1 ? s.y_1 === s.homeY_1 : false) {
      s.alone_1 = 0;
      return Unit_instance;
    }
    s.alone_1 = s.alone_1 + 1 | 0;
    var tmp_0 = s.alone_1;
    if (tmp_0 === (s.patience_1 - 200 | 0)) {
      emit$default($this, 'bleat', s.x_1, s.y_1);
    }
    var tmp_1;
    if (s.alone_1 < s.patience_1) {
      tmp_1 = true;
    } else {
      var tmp_2 = s.alone_1 - s.patience_1 | 0;
      tmp_1 = !((tmp_2 % 108 | 0) === 0);
    }
    if (tmp_1)
      return Unit_instance;
    var d = homeStep($this, s);
    if (d >= 0) {
      s.px_1 = s.x_1;
      s.py_1 = s.y_1;
      s.x_1 = s.x_1 + dx(d) | 0;
      s.y_1 = s.y_1 + dy(d) | 0;
      s.face_1 = d;
      s.hop_1 = 50;
    }
  }
  function homeStep($this, s) {
    var seen = HashSet_init_$Create$();
    var q = ArrayDeque_init_$Create$();
    var dist = HashMap_init_$Create$();
    q.addLast_gaaijb_k$(id($this, s.homeX_1, s.homeY_1));
    // Inline function 'kotlin.collections.set' call
    var key = id($this, s.homeX_1, s.homeY_1);
    dist.put_4fpzoq_k$(key, 0);
    $l$loop_0: while (true) {
      var tmp;
      // Inline function 'kotlin.collections.isNotEmpty' call
      if (!q.isEmpty_y1axqb_k$()) {
        tmp = dist.get_size_woubt6_k$() < 600;
      } else {
        tmp = false;
      }
      if (!tmp) {
        break $l$loop_0;
      }
      var c = q.removeFirst_58pi0k_k$();
      if (!seen.add_utx5q5_k$(c))
        continue $l$loop_0;
      var inductionVariable = 0;
      if (inductionVariable <= 3)
        $l$loop_1: do {
          var d = inductionVariable;
          inductionVariable = inductionVariable + 1 | 0;
          var nx = (c % $this.map_1.w_1 | 0) + dx(d) | 0;
          var ny = (c / $this.map_1.w_1 | 0) + dy(d) | 0;
          var tmp_0;
          if (!($this.map_1.at_iibvv1_k$(nx, ny) === get_FLOOR()) ? true : !($this.gateAt_1.get_wei43m_k$(id($this, nx, ny)) == null)) {
            tmp_0 = true;
          } else {
            var tmp$ret$1;
            $l$block_0: {
              // Inline function 'kotlin.collections.any' call
              var this_0 = $this.plates_1;
              var tmp_1;
              if (isInterface(this_0, Collection)) {
                tmp_1 = this_0.isEmpty_y1axqb_k$();
              } else {
                tmp_1 = false;
              }
              if (tmp_1) {
                tmp$ret$1 = false;
                break $l$block_0;
              }
              var tmp0_iterator = this_0.iterator_jk1svi_k$();
              while (tmp0_iterator.hasNext_bitz1p_k$()) {
                var element = tmp0_iterator.next_20eer_k$();
                // Inline function 'com.davidsnake.game.journey.JourneyGame.homeStep.<anonymous>' call
                if (element.has_b7tqee_k$(nx, ny)) {
                  tmp$ret$1 = true;
                  break $l$block_0;
                }
              }
              tmp$ret$1 = false;
            }
            tmp_0 = tmp$ret$1;
          }
          if (tmp_0)
            continue $l$loop_1;
          var n = id($this, nx, ny);
          // Inline function 'kotlin.collections.contains' call
          // Inline function 'kotlin.collections.containsKey' call
          if (!(isInterface(dist, Map_0) ? dist : THROW_CCE()).containsKey_aw81wo_k$(n)) {
            // Inline function 'kotlin.collections.set' call
            var value = ensureNotNull(dist.get_wei43m_k$(c)) + 1 | 0;
            dist.put_4fpzoq_k$(n, value);
            q.addLast_gaaijb_k$(n);
          }
        }
         while (inductionVariable <= 3);
    }
    var tmp1_elvis_lhs = dist.get_wei43m_k$(id($this, s.x_1, s.y_1));
    var tmp_2;
    if (tmp1_elvis_lhs == null) {
      return -1;
    } else {
      tmp_2 = tmp1_elvis_lhs;
    }
    var here = tmp_2;
    var inductionVariable_0 = 0;
    if (inductionVariable_0 <= 3)
      $l$loop_2: do {
        var d_0 = inductionVariable_0;
        inductionVariable_0 = inductionVariable_0 + 1 | 0;
        var nx_0 = s.x_1 + dx(d_0) | 0;
        var ny_0 = s.y_1 + dy(d_0) | 0;
        var tmp3_elvis_lhs = dist.get_wei43m_k$(id($this, nx_0, ny_0));
        var tmp_3;
        if (tmp3_elvis_lhs == null) {
          continue $l$loop_2;
        } else {
          tmp_3 = tmp3_elvis_lhs;
        }
        var k = tmp_3;
        if ((k < here ? $this.open_68186_k$(nx_0, ny_0) ? true : !($this.seaAt_1.get_wei43m_k$(id($this, nx_0, ny_0)) == null) : false) ? !busy($this, nx_0, ny_0) : false)
          return d_0;
      }
       while (inductionVariable_0 <= 3);
    return -1;
  }
  function harpRoomTick($this, r) {
    var tmp$ret$0;
    $l$block_0: {
      // Inline function 'kotlin.collections.any' call
      var this_0 = $this.harps_1;
      var tmp;
      if (isInterface(this_0, Collection)) {
        tmp = this_0.isEmpty_y1axqb_k$();
      } else {
        tmp = false;
      }
      if (tmp) {
        tmp$ret$0 = false;
        break $l$block_0;
      }
      var tmp0_iterator = this_0.iterator_jk1svi_k$();
      while (tmp0_iterator.hasNext_bitz1p_k$()) {
        var element = tmp0_iterator.next_20eer_k$();
        // Inline function 'com.davidsnake.game.journey.JourneyGame.harpRoomTick.<anonymous>' call
        var tmp_0;
        var containsLower = r.x0__1;
        var containsUpper = r.x1__1;
        var containsArg = element.x_1;
        if (containsLower <= containsArg ? containsArg <= containsUpper : false) {
          var containsLower_0 = r.y0__1;
          var containsUpper_0 = r.y1__1;
          var containsArg_0 = element.y_1;
          tmp_0 = containsLower_0 <= containsArg_0 ? containsArg_0 <= containsUpper_0 : false;
        } else {
          tmp_0 = false;
        }
        if (tmp_0) {
          tmp$ret$0 = true;
          break $l$block_0;
        }
      }
      tmp$ret$0 = false;
    }
    if (tmp$ret$0) {
      $this.nextHarpAt_1 = 0;
      return Unit_instance;
    }
    if ($this.gates_1.get_c1px32_k$(0).need_1 <= $this.harpsTaken_1)
      return Unit_instance;
    if ($this.nextHarpAt_1 === 0) {
      $this.nextHarpAt_1 = $this.now_1 + 40 | 0;
      return Unit_instance;
    }
    if ($this.now_1 < $this.nextHarpAt_1)
      return Unit_instance;
    var inductionVariable = 0;
    if (inductionVariable < 400)
      do {
        var k = inductionVariable;
        inductionVariable = inductionVariable + 1 | 0;
        var x = $this.harpsTaken_1 === 0 ? $this.get_ox_kntnri_k$() - 5 | 0 : $this.rng_1.nextInt_ak696k_k$(r.x0__1, r.x1__1 + 1 | 0);
        var y = $this.harpsTaken_1 === 0 ? $this.get_oy_kntnrh_k$() - 3 | 0 : $this.rng_1.nextInt_ak696k_k$(r.y0__1, r.y1__1 + 1 | 0);
        var far = imul(x - $this.get_ox_kntnri_k$() | 0, x - $this.get_ox_kntnri_k$() | 0) + imul(y - $this.get_oy_kntnrh_k$() | 0, y - $this.get_oy_kntnrh_k$() | 0) | 0;
        if ((($this.map_1.at_iibvv1_k$(x, y) === get_FLOOR() ? !busy($this, x, y) : false) ? far > 16 : false) ? $this.gateAt_1.get_wei43m_k$(id($this, x, y)) == null : false) {
          addHarp($this, new Harp(x, y, true));
          emit$default($this, 'harpBack', x, y);
          return Unit_instance;
        }
      }
       while (inductionVariable < 400);
  }
  function seaTick($this, s) {
    if (s.t_1 < 0) {
      if (s.ch_1.get_on_kntnrs_k$()) {
        s.t_1 = 0;
        emitAt($this, s, 'seaOpen');
      } else {
        var tmp0_iterator = s.ch_1.sources_1.iterator_jk1svi_k$();
        while (tmp0_iterator.hasNext_bitz1p_k$()) {
          var b = tmp0_iterator.next_20eer_k$();
          var tmp;
          var tmp_0;
          if (b instanceof Button) {
            tmp_0 = b.on_1;
          } else {
            tmp_0 = false;
          }
          if (tmp_0) {
            tmp = b.hold_1 === 0;
          } else {
            tmp = false;
          }
          if (tmp) {
            var free = true;
            // Inline function 'com.davidsnake.game.journey.JourneyGame.each' call
            var inductionVariable = b.get_y_1mhr68_k$();
            var last = b.get_y1_kntnkv_k$();
            if (inductionVariable <= last)
              do {
                var y = inductionVariable;
                inductionVariable = inductionVariable + 1 | 0;
                var inductionVariable_0 = b.get_x_1mhr67_k$();
                var last_0 = b.get_x1_kntnlq_k$();
                if (inductionVariable_0 <= last_0)
                  do {
                    var x = inductionVariable_0;
                    inductionVariable_0 = inductionVariable_0 + 1 | 0;
                    // Inline function 'com.davidsnake.game.journey.JourneyGame.seaTick.<anonymous>' call
                    var c = id($this, x, y);
                    if (busy($this, c % $this.map_1.w_1 | 0, c / $this.map_1.w_1 | 0))
                      free = false;
                  }
                   while (!(x === last_0));
              }
               while (!(y === last));
            if (free)
              b.on_1 = false;
          }
        }
      }
      return Unit_instance;
    }
    var i = id($this, $this.get_ox_kntnri_k$(), $this.get_oy_kntnrh_k$());
    var here = s.k_1.get_wei43m_k$(i);
    s.t_1 = s.t_1 + ((here == null ? s.t_1 > s.hold_1 : false) ? 3 : 1) | 0;
    if ((!(here == null) ? $this.state_1.equals(State_PLAY_getInstance()) : false) ? here < s.closedTo_i2n4lj_k$() - 0.4 : false) {
      emit$default($this, 'swept', $this.headX_1, $this.headY_1);
      if ($this.notes_1 === 0)
        return fall($this, $this.dir_1);
      // Inline function 'kotlin.math.max' call
      var b_0 = $this.notes_1 - 1 | 0;
      var tmp$ret$0 = Math.max(0, b_0);
      scatter($this, tmp$ret$0);
      $this.riseNotes_1 = $this.notes_1;
      down($this);
      $this.ashore_1 = shore($this, s);
      return Unit_instance;
    }
    if (s.closedTo_i2n4lj_k$() > s.len_1 + 0.5) {
      resetSea($this, s);
    }
  }
  function resetSea($this, s) {
    s.t_1 = -1;
    var tmp0_iterator = s.ch_1.sources_1.iterator_jk1svi_k$();
    while (tmp0_iterator.hasNext_bitz1p_k$()) {
      var src = tmp0_iterator.next_20eer_k$();
      if (src instanceof Button)
        src.on_1 = $this.state_1.equals(State_PLAY_getInstance()) ? src.has_b7tqee_k$($this.get_ox_kntnri_k$(), $this.get_oy_kntnrh_k$()) : false;
    }
    emitAt($this, s, 'seaShut');
  }
  function emitAt($this, s, kind) {
    var tmp$ret$0;
    $l$block_0: {
      // Inline function 'kotlin.collections.minByOrNull' call
      var iterator = s.cells_1.iterator_jk1svi_k$();
      if (!iterator.hasNext_bitz1p_k$()) {
        tmp$ret$0 = null;
        break $l$block_0;
      }
      var minElem = iterator.next_20eer_k$();
      if (!iterator.hasNext_bitz1p_k$()) {
        tmp$ret$0 = minElem;
        break $l$block_0;
      }
      // Inline function 'com.davidsnake.game.journey.JourneyGame.emitAt.<anonymous>' call
      var it = minElem;
      var minValue = abs((it % $this.map_1.w_1 | 0) - $this.get_ox_kntnri_k$() | 0) + abs((it / $this.map_1.w_1 | 0) - $this.get_oy_kntnrh_k$() | 0) | 0;
      do {
        var e = iterator.next_20eer_k$();
        // Inline function 'com.davidsnake.game.journey.JourneyGame.emitAt.<anonymous>' call
        var v = abs((e % $this.map_1.w_1 | 0) - $this.get_ox_kntnri_k$() | 0) + abs((e / $this.map_1.w_1 | 0) - $this.get_oy_kntnrh_k$() | 0) | 0;
        if (compareTo(minValue, v) > 0) {
          minElem = e;
          minValue = v;
        }
      }
       while (iterator.hasNext_bitz1p_k$());
      tmp$ret$0 = minElem;
    }
    var tmp0_elvis_lhs = tmp$ret$0;
    var tmp;
    if (tmp0_elvis_lhs == null) {
      return Unit_instance;
    } else {
      tmp = tmp0_elvis_lhs;
    }
    var c = tmp;
    emit$default($this, kind, c % $this.map_1.w_1 | 0, c / $this.map_1.w_1 | 0);
  }
  function flies($this, x, y) {
    var tmp;
    if (!($this.map_1.at_iibvv1_k$(x, y) === get_SOLID())) {
      var tmp0_safe_receiver = $this.gateAt_1.get_wei43m_k$(id($this, x, y));
      var tmp_0;
      if (tmp0_safe_receiver == null) {
        tmp_0 = null;
      } else {
        // Inline function 'kotlin.let' call
        // Inline function 'kotlin.contracts.contract' call
        // Inline function 'com.davidsnake.game.journey.JourneyGame.flies.<anonymous>' call
        tmp_0 = tmp0_safe_receiver.open_1 > 0.8;
      }
      var tmp1_elvis_lhs = tmp_0;
      tmp = tmp1_elvis_lhs == null ? true : tmp1_elvis_lhs;
    } else {
      tmp = false;
    }
    return tmp;
  }
  function ropeAt($this, sx, sy, d, len) {
    var inductionVariable = 1;
    if (inductionVariable <= len)
      do {
        var i = inductionVariable;
        inductionVariable = inductionVariable + 1 | 0;
        var t = $this.targetAt_1.get_wei43m_k$(id($this, sx + imul(dx(d), i) | 0, sy + imul(dy(d), i) | 0));
        if ((!(t == null) ? t.rope_1 : false) ? !t.on_1 : false)
          return i;
      }
       while (!(i === len));
    return -1;
  }
  function ropeOn($this, sx, sy, d, len) {
    var i = ropeAt($this, sx, sy, d, len);
    return i < 0 ? null : $this.targetAt_1.get_wei43m_k$(id($this, sx + imul(dx(d), i) | 0, sy + imul(dy(d), i) | 0));
  }
  function predict($this, n) {
    var x = $this.get_ox_kntnri_k$();
    var y = $this.get_oy_kntnrh_k$();
    var d = $this.dir_1;
    var inductionVariable = 0;
    if (inductionVariable < n)
      $l$loop: do {
        var i = inductionVariable;
        inductionVariable = inductionVariable + 1 | 0;
        if (!$this.open_68186_k$(x + dx(d) | 0, y + dy(d) | 0)) {
          var best = -1;
          var g = $this.goalAt_ichqze_k$(x, y);
          var inductionVariable_0 = 0;
          if (inductionVariable_0 <= 3)
            do {
              var k = inductionVariable_0;
              inductionVariable_0 = inductionVariable_0 + 1 | 0;
              var e = $this.goalAt_ichqze_k$(x + dx(k) | 0, y + dy(k) | 0);
              if ((0 <= e ? e < g : false) ? $this.open_68186_k$(x + dx(k) | 0, y + dy(k) | 0) : false) {
                best = k;
                g = e;
              }
            }
             while (inductionVariable_0 <= 3);
          if (best < 0)
            break $l$loop;
          d = best;
        }
        x = x + dx(d) | 0;
        y = y + dy(d) | 0;
      }
       while (inductionVariable < n);
    $this.ahead_1[0] = x;
    $this.ahead_1[1] = y;
    $this.ahead_1[2] = d;
  }
  function lerp($this, a, b) {
    return a + (b - a) * $this.far_1;
  }
  function _get_pause__cy7k2t($this) {
    return $this.pauseAt_b2oacd_k$($this.far_1);
  }
  function _get_aim__e65624($this) {
    return aimAt($this, $this.far_1);
  }
  function aimAt($this, f) {
    return numberToInt(63 + 45 * (1 - f));
  }
  function _get_pair__dbvnap($this) {
    return $this.pairAt_msffnr_k$($this.far_1);
  }
  function _get_along__jvy31o($this) {
    return lerp($this, 0.12, 0.32);
  }
  function attackTick($this) {
    var tmp;
    if ($this.state_1.equals(State_PLAY_getInstance())) {
      var tmp$ret$1;
      $l$block: {
        // Inline function 'kotlin.collections.lastOrNull' call
        var this_0 = $this.attacks_1;
        var iterator = this_0.listIterator_70e65o_k$(this_0.get_size_woubt6_k$());
        while (iterator.hasPrevious_qh0629_k$()) {
          var element = iterator.previous_l2dfd5_k$();
          // Inline function 'com.davidsnake.game.journey.JourneyGame.attackTick.<anonymous>' call
          if (element.has_b7tqee_k$($this.get_ox_kntnri_k$(), $this.get_oy_kntnrh_k$())) {
            tmp$ret$1 = element;
            break $l$block;
          }
        }
        tmp$ret$1 = null;
      }
      tmp = tmp$ret$1;
    } else {
      tmp = $this.attackNow_1;
    }
    var a = tmp;
    if (!(a === $this.attackNow_1)) {
      if (!(a == null) ? a.rate_1 > 0.0 : false) {
        var tmp_0;
        if (a.along_1 < 0.0) {
          var tmp$ret$2;
          $l$block_1: {
            // Inline function 'kotlin.collections.any' call
            var this_1 = $this.rooms_1;
            var tmp_1;
            if (isInterface(this_1, Collection)) {
              tmp_1 = this_1.isEmpty_y1axqb_k$();
            } else {
              tmp_1 = false;
            }
            if (tmp_1) {
              tmp$ret$2 = false;
              break $l$block_1;
            }
            var tmp0_iterator = this_1.iterator_jk1svi_k$();
            while (tmp0_iterator.hasNext_bitz1p_k$()) {
              var element_0 = tmp0_iterator.next_20eer_k$();
              // Inline function 'com.davidsnake.game.journey.JourneyGame.attackTick.<anonymous>' call
              if ((element_0.x0__1 === a.x0__1 ? element_0.y0__1 === a.y0__1 : false) ? element_0.x1__1 === a.x1__1 : false) {
                tmp$ret$2 = true;
                break $l$block_1;
              }
            }
            tmp$ret$2 = false;
          }
          tmp_0 = tmp$ret$2;
        } else {
          tmp_0 = false;
        }
        if (tmp_0) {
          var tmp_2 = $this;
          // Inline function 'kotlin.math.max' call
          var a_0 = $this.attackWait_1;
          tmp_2.attackWait_1 = Math.max(a_0, 1600);
        } else {
          var tmp0_safe_receiver = $this.attackNow_1;
          var tmp1_elvis_lhs = tmp0_safe_receiver == null ? null : tmp0_safe_receiver.rate_1;
          if ((tmp1_elvis_lhs == null ? 0.0 : tmp1_elvis_lhs) <= 0.0) {
            var tmp_3 = $this;
            // Inline function 'kotlin.math.max' call
            var a_1 = $this.attackWait_1;
            tmp_3.attackWait_1 = Math.max(a_1, 240);
          }
        }
      }
      $this.attackNow_1 = a;
    }
    if ($this.attackWait_1 > 0) {
      $this.attackWait_1 = $this.attackWait_1 - 1 | 0;
      return Unit_instance;
    }
    if ((((a == null ? true : a.rate_1 <= 0.0) ? true : $this.state_1.equals(State_WAIT_getInstance())) ? true : $this.state_1.equals(State_WON_getInstance())) ? true : $this.how_1.get_6bo4tg_k$('spears') <= 0.0)
      return Unit_instance;
    if ($this.camera_1.get_sliding_xs73jv_k$())
      return Unit_instance;
    var tmp$ret$6;
    $l$block_3: {
      // Inline function 'kotlin.collections.any' call
      var this_2 = $this.sauls_1;
      var tmp_4;
      if (isInterface(this_2, Collection)) {
        tmp_4 = this_2.isEmpty_y1axqb_k$();
      } else {
        tmp_4 = false;
      }
      if (tmp_4) {
        tmp$ret$6 = false;
        break $l$block_3;
      }
      var tmp0_iterator_0 = this_2.iterator_jk1svi_k$();
      while (tmp0_iterator_0.hasNext_bitz1p_k$()) {
        var element_1 = tmp0_iterator_0.next_20eer_k$();
        // Inline function 'com.davidsnake.game.journey.JourneyGame.attackTick.<anonymous>' call
        if (!element_1.thrown_1 ? element_1.tower_1 == null : false) {
          tmp$ret$6 = true;
          break $l$block_3;
        }
      }
      tmp$ret$6 = false;
    }
    if (tmp$ret$6)
      return Unit_instance;
    var made = attack($this, a) ? 1 : 0;
    if ((made === 1 ? $this.rng_1.nextDouble_s2xvfg_k$() < _get_pair__dbvnap($this) : false) ? attack($this, a) : false) {
      made = made + 1 | 0;
    }
    $this.attackWait_1 = made === 0 ? 20 : numberToInt(_get_pause__cy7k2t($this) / a.rate_1 * 200 * (0.7 + 0.6 * $this.rng_1.nextDouble_s2xvfg_k$()) * 100 / $this.how_1.get_6bo4tg_k$('spears'));
  }
  function attack($this, a) {
    var part = a.along_1 >= 0.0 ? a.along_1 : _get_along__jvy31o($this);
    var inductionVariable = 0;
    if (inductionVariable < 24)
      $l$loop_2: do {
        var k = inductionVariable;
        inductionVariable = inductionVariable + 1 | 0;
        predict($this, $this.rng_1.nextInt_ak696k_k$(2, 7));
        var tmp;
        if ($this.rng_1.nextDouble_s2xvfg_k$() < part) {
          tmp = $this.rng_1.nextDouble_s2xvfg_k$() < 0.75 ? ($this.ahead_1[2] + 2 | 0) % 4 | 0 : $this.ahead_1[2];
        } else {
          tmp = ($this.ahead_1[2] + ($this.rng_1.nextBoolean_nfdk1h_k$() ? 1 : 3) | 0) % 4 | 0;
        }
        var d = tmp;
        var px = $this.ahead_1[0];
        var py = $this.ahead_1[1];
        if (!$this.isPath_ypu627_k$(px, py))
          continue $l$loop_2;
        var tmp1_elvis_lhs = $this.lane_34wpas_k$(px, py, d);
        var tmp_0;
        if (tmp1_elvis_lhs == null) {
          continue $l$loop_2;
        } else {
          tmp_0 = tmp1_elvis_lhs;
        }
        var l = tmp_0;
        if (l.len_1 < 2 ? true : !good($this, l))
          continue $l$loop_2;
        var near = abs(l.sx_1 - $this.get_ox_kntnri_k$() | 0) + abs(l.sy_1 - $this.get_oy_kntnrh_k$() | 0) | 0;
        var back = $this.lane_34wpas_k$(px, py, (d + 2 | 0) % 4 | 0);
        var tmp_1;
        if ((((!(back == null) ? good($this, back) : false) ? (abs(back.sx_1 - $this.get_ox_kntnri_k$() | 0) + abs(back.sy_1 - $this.get_oy_kntnrh_k$() | 0) | 0) > near : false) ? $this.rng_1.nextDouble_s2xvfg_k$() < 0.7 : false) ? fair($this, back, _get_aim__e65624($this) + 90 | 0) : false) {
          tmp_1 = back;
        } else if (fair($this, l, _get_aim__e65624($this) + 90 | 0)) {
          tmp_1 = l;
        } else {
          continue $l$loop_2;
        }
        var from = tmp_1;
        $this.sauls_1.add_utx5q5_k$(new Saul(from, $this.now_1, _get_aim__e65624($this), null));
        emit$default($this, 'saul', from.sx_1, from.sy_1);
        return true;
      }
       while (inductionVariable < 24);
    return false;
  }
  function good($this, l) {
    var x = l.sx_1;
    var y = l.sy_1;
    if ((abs(l.sx_1 - $this.get_ox_kntnri_k$() | 0) + abs(l.sy_1 - $this.get_oy_kntnrh_k$() | 0) | 0) < 3)
      return false;
    var tmp;
    if (!$this.outside_1[id($this, l.sx_1, l.sy_1)] ? true : !$this.camera_1.shows_yzbdm2_k$(x, y)) {
      tmp = true;
    } else {
      var tmp$ret$0;
      $l$block_0: {
        // Inline function 'kotlin.collections.any' call
        var this_0 = $this.darks_1;
        var tmp_0;
        if (isInterface(this_0, Collection)) {
          tmp_0 = this_0.isEmpty_y1axqb_k$();
        } else {
          tmp_0 = false;
        }
        if (tmp_0) {
          tmp$ret$0 = false;
          break $l$block_0;
        }
        var tmp0_iterator = this_0.iterator_jk1svi_k$();
        while (tmp0_iterator.hasNext_bitz1p_k$()) {
          var element = tmp0_iterator.next_20eer_k$();
          // Inline function 'com.davidsnake.game.journey.JourneyGame.good.<anonymous>' call
          if (element.has_mybgva_k$(x, y)) {
            tmp$ret$0 = true;
            break $l$block_0;
          }
        }
        tmp$ret$0 = false;
      }
      tmp = tmp$ret$0;
    }
    if (tmp)
      return false;
    var tmp_1;
    if ($this.map_1.at_iibvv1_k$(l.sx_1, l.sy_1) === get_GAP() ? $this.onGap_1vhtvt_k$(x, y) === '-' : false) {
      tmp_1 = true;
    } else {
      var tmp$ret$3;
      $l$block_1: {
        // Inline function 'kotlin.collections.lastOrNull' call
        var this_1 = $this.gaps_1;
        var iterator = this_1.listIterator_70e65o_k$(this_1.get_size_woubt6_k$());
        while (iterator.hasPrevious_qh0629_k$()) {
          var element_0 = iterator.previous_l2dfd5_k$();
          // Inline function 'com.davidsnake.game.journey.JourneyGame.good.<anonymous>' call
          if (element_0.has_mybgva_k$(x, y)) {
            tmp$ret$3 = element_0;
            break $l$block_1;
          }
        }
        tmp$ret$3 = null;
      }
      var tmp0_safe_receiver = tmp$ret$3;
      tmp_1 = (tmp0_safe_receiver == null ? null : tmp0_safe_receiver.what_1) === '-';
    }
    if (tmp_1)
      return false;
    // Inline function 'kotlin.collections.contains' call
    var this_2 = $this.targetAt_1;
    // Inline function 'kotlin.collections.containsKey' call
    var key = id($this, l.sx_1, l.sy_1);
    if ((isInterface(this_2, Map_0) ? this_2 : THROW_CCE()).containsKey_aw81wo_k$(key))
      return false;
    var ex = l.sx_1 + imul(dx(l.d_1), l.len_1) | 0;
    var ey = l.sy_1 + imul(dy(l.d_1), l.len_1) | 0;
    var tmp_2;
    var tmp$ret$6;
    $l$block_3: {
      // Inline function 'kotlin.collections.any' call
      var this_3 = $this.plates_1;
      var tmp_3;
      if (isInterface(this_3, Collection)) {
        tmp_3 = this_3.isEmpty_y1axqb_k$();
      } else {
        tmp_3 = false;
      }
      if (tmp_3) {
        tmp$ret$6 = false;
        break $l$block_3;
      }
      var tmp0_iterator_0 = this_3.iterator_jk1svi_k$();
      while (tmp0_iterator_0.hasNext_bitz1p_k$()) {
        var element_1 = tmp0_iterator_0.next_20eer_k$();
        // Inline function 'com.davidsnake.game.journey.JourneyGame.good.<anonymous>' call
        if (element_1.has_b7tqee_k$(ex, ey)) {
          tmp$ret$6 = true;
          break $l$block_3;
        }
      }
      tmp$ret$6 = false;
    }
    if (tmp$ret$6) {
      tmp_2 = true;
    } else {
      var tmp$ret$8;
      $l$block_5: {
        // Inline function 'kotlin.collections.any' call
        var this_4 = $this.buttons_1;
        var tmp_4;
        if (isInterface(this_4, Collection)) {
          tmp_4 = this_4.isEmpty_y1axqb_k$();
        } else {
          tmp_4 = false;
        }
        if (tmp_4) {
          tmp$ret$8 = false;
          break $l$block_5;
        }
        var tmp0_iterator_1 = this_4.iterator_jk1svi_k$();
        while (tmp0_iterator_1.hasNext_bitz1p_k$()) {
          var element_2 = tmp0_iterator_1.next_20eer_k$();
          // Inline function 'com.davidsnake.game.journey.JourneyGame.good.<anonymous>' call
          if (element_2.has_b7tqee_k$(ex, ey)) {
            tmp$ret$8 = true;
            break $l$block_5;
          }
        }
        tmp$ret$8 = false;
      }
      tmp_2 = tmp$ret$8;
    }
    if (tmp_2)
      return false;
    var inductionVariable = 1;
    var last = l.len_1;
    if (inductionVariable <= last)
      do {
        var i = inductionVariable;
        inductionVariable = inductionVariable + 1 | 0;
        if (!($this.portalAt_1.get_wei43m_k$(id($this, l.sx_1 + imul(dx(l.d_1), i) | 0, l.sy_1 + imul(dy(l.d_1), i) | 0)) == null))
          return false;
      }
       while (!(i === last));
    var tmp_5;
    if ($this.map_1.at_iibvv1_k$(l.sx_1, l.sy_1) === get_SOLID()) {
      var tmp$ret$10;
      $l$block_7: {
        // Inline function 'kotlin.collections.any' call
        var this_5 = $this.towers_1;
        var tmp_6;
        if (isInterface(this_5, Collection)) {
          tmp_6 = this_5.isEmpty_y1axqb_k$();
        } else {
          tmp_6 = false;
        }
        if (tmp_6) {
          tmp$ret$10 = false;
          break $l$block_7;
        }
        var tmp0_iterator_2 = this_5.iterator_jk1svi_k$();
        while (tmp0_iterator_2.hasNext_bitz1p_k$()) {
          var element_3 = tmp0_iterator_2.next_20eer_k$();
          // Inline function 'com.davidsnake.game.journey.JourneyGame.good.<anonymous>' call
          var tmp_7;
          var tmp_8;
          if (!(element_3.saul_1 == null)) {
            // Inline function 'kotlin.math.abs' call
            var x_0 = element_3.get_px_kntnqn_k$() - l.sx_1;
            tmp_8 = Math.abs(x_0) < 1.5;
          } else {
            tmp_8 = false;
          }
          if (tmp_8) {
            // Inline function 'kotlin.math.abs' call
            var x_1 = element_3.get_py_kntnqm_k$() - l.sy_1;
            tmp_7 = Math.abs(x_1) < 1.5;
          } else {
            tmp_7 = false;
          }
          if (tmp_7) {
            tmp$ret$10 = true;
            break $l$block_7;
          }
        }
        tmp$ret$10 = false;
      }
      tmp_5 = tmp$ret$10;
    } else {
      tmp_5 = false;
    }
    if (tmp_5)
      return false;
    var tmp$ret$14;
    $l$block_9: {
      // Inline function 'kotlin.collections.none' call
      var this_6 = $this.sauls_1;
      var tmp_9;
      if (isInterface(this_6, Collection)) {
        tmp_9 = this_6.isEmpty_y1axqb_k$();
      } else {
        tmp_9 = false;
      }
      if (tmp_9) {
        tmp$ret$14 = true;
        break $l$block_9;
      }
      var tmp0_iterator_3 = this_6.iterator_jk1svi_k$();
      while (tmp0_iterator_3.hasNext_bitz1p_k$()) {
        var element_4 = tmp0_iterator_3.next_20eer_k$();
        // Inline function 'com.davidsnake.game.journey.JourneyGame.good.<anonymous>' call
        if ((abs(element_4.lane_1.sx_1 - l.sx_1 | 0) + abs(element_4.lane_1.sy_1 - l.sy_1 | 0) | 0) < 3) {
          tmp$ret$14 = false;
          break $l$block_9;
        }
      }
      tmp$ret$14 = true;
    }
    return tmp$ret$14;
  }
  function fair($this, l, wait) {
    var lanes = ArrayList_init_$Create$();
    var at = ArrayList_init_$Create$();
    var tmp0_iterator = $this.spears_1.iterator_jk1svi_k$();
    while (tmp0_iterator.hasNext_bitz1p_k$()) {
      var s = tmp0_iterator.next_20eer_k$();
      if (!s.done_1) {
        lanes.add_utx5q5_k$(s.lane_1);
        at.add_utx5q5_k$(s.born_1 - $this.now_1 | 0);
      }
    }
    var tmp1_iterator = $this.sauls_1.iterator_jk1svi_k$();
    while (tmp1_iterator.hasNext_bitz1p_k$()) {
      var s_0 = tmp1_iterator.next_20eer_k$();
      if (!s_0.thrown_1) {
        lanes.add_utx5q5_k$(s_0.lane_1);
        at.add_utx5q5_k$(((s_0.born_1 + s_0.aim_1 | 0) + 90 | 0) - $this.now_1 | 0);
      }
    }
    lanes.add_utx5q5_k$(l);
    at.add_utx5q5_k$(wait);
    var end = 0;
    var inductionVariable = 0;
    var last = lanes.get_size_woubt6_k$() - 1 | 0;
    if (inductionVariable <= last)
      do {
        var i = inductionVariable;
        inductionVariable = inductionVariable + 1 | 0;
        // Inline function 'kotlin.math.max' call
        var a = end;
        var b = at.get_c1px32_k$(i) + imul(lanes.get_c1px32_k$(i).len_1, 9) | 0;
        end = Math.max(a, b);
      }
       while (inductionVariable <= last);
    // Inline function 'kotlin.math.min' call
    var b_0 = (end / 36 | 0) + 2 | 0;
    var steps = Math.min(14, b_0);
    var cells = HashSet_init_$Create$();
    cells.add_utx5q5_k$(imul(id($this, $this.get_ox_kntnri_k$(), $this.get_oy_kntnrh_k$()), 4) + $this.dir_1 | 0);
    var t0 = 18 - $this.get_sinceBorder_z0j89p_k$() | 0;
    var inductionVariable_0 = 1;
    if (inductionVariable_0 <= steps)
      do {
        var j = inductionVariable_0;
        inductionVariable_0 = inductionVariable_0 + 1 | 0;
        var from = (t0 + imul(j, 36) | 0) - 18 | 0;
        var to = from + 36 | 0;
        var next = HashSet_init_$Create$();
        var tmp4_iterator = cells.iterator_jk1svi_k$();
        while (tmp4_iterator.hasNext_bitz1p_k$()) {
          var c = tmp4_iterator.next_20eer_k$();
          var cd = c % 4 | 0;
          var cx = (c / 4 | 0) % $this.map_1.w_1 | 0;
          var cy = (c / 4 | 0) / $this.map_1.w_1 | 0;
          var inductionVariable_1 = 0;
          if (inductionVariable_1 <= 2)
            $l$loop_2: do {
              var turn = inductionVariable_1;
              inductionVariable_1 = inductionVariable_1 + 1 | 0;
              if (turn > 0 ? (t0 + imul(j, 36) | 0) < 70 : false)
                continue $l$loop_2;
              var nd;
              switch (turn) {
                case 0:
                  nd = cd;
                  break;
                case 1:
                  nd = (cd + 1 | 0) % 4 | 0;
                  break;
                default:
                  nd = (cd + 3 | 0) % 4 | 0;
                  break;
              }
              var nx = {_v: cx + dx(nd) | 0};
              var ny = {_v: cy + dy(nd) | 0};
              if (!$this.open_68186_k$(nx._v, ny._v)) {
                if (turn > 0)
                  continue $l$loop_2;
                nx._v = cx;
                ny._v = cy;
              }
              if (fair$hit(lanes, ny, nx, at, to, from))
                continue $l$loop_2;
              var p = (!(nx._v === cx) ? true : !(ny._v === cy)) ? $this.portalAt_1.get_wei43m_k$(id($this, nx._v, ny._v)) : null;
              if (!(p == null)) {
                nx._v = p.get_other_iwivon_k$().x_1;
                ny._v = p.get_other_iwivon_k$().y_1;
                if (fair$hit(lanes, ny, nx, at, to, from))
                  continue $l$loop_2;
              }
              next.add_utx5q5_k$(imul(id($this, nx._v, ny._v), 4) + nd | 0);
            }
             while (inductionVariable_1 <= 2);
        }
        if (next.isEmpty_y1axqb_k$())
          return false;
        cells = next;
      }
       while (!(j === steps));
    return true;
  }
  function towerTick($this, t) {
    var s = t.saul_1;
    var tmp;
    if ($this.now_1 < t.downUntil_1 ? true : t.on_1) {
      tmp = true;
    } else {
      var tmp_0 = $this.now_1 - t.hitAt_1 | 0;
      tmp = tmp_0 < 150;
    }
    if (tmp)
      return Unit_instance;
    var hot = 1 - 0.22 * t.hit_1;
    var f = t.calm_1 ? 0.0 : $this.far_1;
    if (!(s == null)) {
      if (s.thrown_1 ? ($this.now_1 - s.born_1 | 0) > ((s.aim_1 + 90 | 0) + 60 | 0) : false) {
        t.saul_1 = null;
        t.wait_1 = numberToInt((110 - 60 * f + $this.rng_1.nextInt_kn2qxo_k$(60)) * hot);
      }
      return Unit_instance;
    }
    if (t.wait_1 > 0) {
      t.wait_1 = t.wait_1 - 1 | 0;
    }
    var tmp_1;
    var tmp_2;
    if (!$this.state_1.equals(State_PLAY_getInstance())) {
      tmp_2 = true;
    } else {
      var containsLower = t.ax0__1;
      var containsUpper = t.ax1__1;
      var containsArg = $this.get_ox_kntnri_k$();
      tmp_2 = !(containsLower <= containsArg ? containsArg <= containsUpper : false);
    }
    if (tmp_2) {
      tmp_1 = true;
    } else {
      var containsLower_0 = t.ay0__1;
      var containsUpper_0 = t.ay1__1;
      var containsArg_0 = $this.get_oy_kntnrh_k$();
      tmp_1 = !(containsLower_0 <= containsArg_0 ? containsArg_0 <= containsUpper_0 : false);
    }
    if (tmp_1)
      return Unit_instance;
    var want = coerceIn(!(dx(t.dir_1) === 0) ? $this.get_oy_kntnrh_k$() - t.y0__1 | 0 : $this.get_ox_kntnri_k$() - t.x0__1 | 0, 0.0, t.along_1);
    var step = 0.038461538461538464;
    // Inline function 'kotlin.math.abs' call
    var x = want - t.pos_1;
    if (Math.abs(x) > step) {
      t.pos_1 = t.pos_1 + (want > t.pos_1 ? step : -step);
      return Unit_instance;
    }
    t.pos_1 = want;
    if (t.wait_1 > 0)
      return Unit_instance;
    if (!$this.camera_1.holds_9j2f1o_k$(t.get_px_kntnqn_k$(), t.get_py_kntnqm_k$()) ? t.unseen_1 < 240 : false) {
      t.unseen_1 = t.unseen_1 + 1 | 0;
      return Unit_instance;
    }
    t.unseen_1 = 0;
    var sx = !(dx(t.dir_1) === 0) ? t.x0__1 : t.x0__1 + numberToInt(t.pos_1) | 0;
    var sy = !(dx(t.dir_1) === 0) ? t.y0__1 + numberToInt(t.pos_1) | 0 : t.y0__1;
    var tmp_3 = t;
    // Inline function 'kotlin.also' call
    var this_0 = new Saul($this.laneFrom_hwcxvn_k$(sx, sy, t.dir_1, true), $this.now_1, numberToInt((aimAt($this, f) - 23 | 0) * hot), t);
    // Inline function 'kotlin.contracts.contract' call
    // Inline function 'com.davidsnake.game.journey.JourneyGame.towerTick.<anonymous>' call
    $this.sauls_1.add_utx5q5_k$(this_0);
    tmp_3.saul_1 = this_0;
    emit$default($this, 'saul', sx, sy);
  }
  function spearTick($this) {
    var tmp0_iterator = $this.towers_1.iterator_jk1svi_k$();
    while (tmp0_iterator.hasNext_bitz1p_k$()) {
      var t = tmp0_iterator.next_20eer_k$();
      towerTick($this, t);
    }
    attackTick($this);
    var tmp1_iterator = $this.sauls_1.iterator_jk1svi_k$();
    $l$loop: while (tmp1_iterator.hasNext_bitz1p_k$()) {
      var s = tmp1_iterator.next_20eer_k$();
      var age = $this.now_1 - s.born_1 | 0;
      if (s.hitAt_1 >= 0) {
        if (($this.now_1 - s.hitAt_1 | 0) > 130)
          s.gone_1 = true;
        continue $l$loop;
      }
      if (age === s.aim_1) {
        emit$default($this, 'aim', s.lane_1.sx_1, s.lane_1.sy_1);
      }
      if (!s.thrown_1 ? age >= (s.aim_1 + 90 | 0) : false) {
        s.thrown_1 = true;
        var l = $this.laneFrom_hwcxvn_k$(s.lane_1.sx_1, s.lane_1.sy_1, s.lane_1.d_1, !(s.tower_1 == null));
        $this.spears_1.add_utx5q5_k$(new Spear(l, $this.now_1));
        emit$default($this, 'throw', l.sx_1, l.sy_1);
      }
      if (age > ((s.aim_1 + 90 | 0) + 170 | 0) ? true : s.hitAt_1 >= 0 ? ($this.now_1 - s.hitAt_1 | 0) > 130 : false)
        s.gone_1 = true;
    }
    removeAll($this.sauls_1, JourneyGame$spearTick$lambda);
    var tmp2_iterator = $this.spears_1.iterator_jk1svi_k$();
    $l$loop_0: while (tmp2_iterator.hasNext_bitz1p_k$()) {
      var s_0 = tmp2_iterator.next_20eer_k$();
      var l_0 = s_0.lane_1;
      var at = ($this.now_1 - s_0.born_1 | 0) / 9.0;
      var x = l_0.sx_1 + dx(l_0.d_1) * at;
      var y = l_0.sy_1 + dy(l_0.d_1) * at;
      if ($this.state_1.equals(State_PLAY_getInstance()) ? !$this.get_safe_wou5ee_k$() : false) {
        var along = ($this.headX_1 - x) * dx(l_0.d_1) + ($this.headY_1 - y) * dy(l_0.d_1);
        // Inline function 'kotlin.math.abs' call
        var x_0 = ($this.headX_1 - x) * dy(l_0.d_1);
        var tmp = Math.abs(x_0);
        // Inline function 'kotlin.math.abs' call
        var x_1 = ($this.headY_1 - y) * dx(l_0.d_1);
        var side = tmp + Math.abs(x_1);
        var tmp_0;
        if (side < 0.55) {
          // Inline function 'kotlin.math.abs' call
          tmp_0 = Math.abs(along) < 0.55;
        } else {
          tmp_0 = false;
        }
        if (tmp_0) {
          hurt($this, l_0.d_1);
        }
      }
      var n = numberToInt(at + 0.5);
      var wool = (1 <= n ? n <= l_0.len_1 : false) ? sheepOn($this, l_0.sx_1 + imul(dx(l_0.d_1), n) | 0, l_0.sy_1 + imul(dy(l_0.d_1), n) | 0) : null;
      if (!(wool == null)) {
        s_0.done_1 = true;
        inWool($this, wool, 'spear', s_0.lane_1.d_1);
        continue $l$loop_0;
      }
      if ((!(l_0.target_1 == null) ? at >= l_0.targetAt_1 : false) ? !s_0.struck_1 : false) {
        s_0.struck_1 = true;
        if (l_0.target_1.get_rings_ixzd3u_k$()) {
          strike($this, l_0.target_1);
        }
      }
      if (at >= l_0.len_1) {
        s_0.done_1 = true;
        if (l_0.splash_1) {
          emit$default($this, 'splash', x, y, $this.onGap_1vhtvt_k$(x, y));
        } else if (l_0.target_1 == null ? true : l_0.target_1.rope_1) {
          $this.stuckSpears_1.add_utx5q5_k$(new StuckSpear(l_0.sx_1 + imul(dx(l_0.d_1), l_0.len_1) | 0, l_0.sy_1 + imul(dy(l_0.d_1), l_0.len_1) | 0, l_0.d_1, $this.now_1));
          if ($this.stuckSpears_1.get_size_woubt6_k$() > 14) {
            $this.stuckSpears_1.removeAt_6niowx_k$(0);
          }
          emit$default($this, 'stick', x, y);
        }
      }
    }
    removeAll($this.spears_1, JourneyGame$spearTick$lambda_0);
  }
  function strike($this, t) {
    t.on_1 = true;
    t.onAt_1 = $this.now_1;
    emit$default($this, t.rope_1 ? 'cutRope' : 'gong', t.get_midX_woqhcp_k$(), t.get_midY_woqhcq_k$(), t.ch_1.name_1);
  }
  function clang($this, t, dir) {
    t.clangAt_1 = $this.now_1;
    emit$default($this, 'clang', t.x_1 - 0.4 * dx(dir), t.y_1 - 0.4 * dy(dir), VOID, dir);
  }
  function inWool($this, s, what, dir) {
    s.noAt_1 = $this.now_1;
    emit($this, 'wool', s.x_1, s.y_1, what, dir);
    if (($this.now_1 - s.bleatAt_1 | 0) > 100) {
      s.bleatAt_1 = $this.now_1;
      emit$default($this, 'bleat', s.x_1, s.y_1);
    }
  }
  function stoneTick($this) {
    var tmp0_iterator = $this.stones_1.iterator_jk1svi_k$();
    $l$loop_6: while (tmp0_iterator.hasNext_bitz1p_k$()) {
      var s = tmp0_iterator.next_20eer_k$();
      if (s.k_1 === 0) {
        var nx = s.x_1 + dx(s.d_1) | 0;
        var ny = s.y_1 + dy(s.d_1) | 0;
        var i = $this.map_1.inside_c6756s_k$(nx, ny) ? id($this, nx, ny) : -1;
        var t = $this.targetAt_1.get_wei43m_k$(i);
        var tmp$ret$5;
        $l$block: {
          // Inline function 'kotlin.collections.firstOrNull' call
          var tmp0_iterator_0 = $this.towers_1.iterator_jk1svi_k$();
          while (tmp0_iterator_0.hasNext_bitz1p_k$()) {
            var element = tmp0_iterator_0.next_20eer_k$();
            // Inline function 'com.davidsnake.game.journey.JourneyGame.stoneTick.<anonymous>' call
            var tmp;
            if ($this.now_1 >= element.downUntil_1 ? !element.on_1 : false) {
              // Inline function 'kotlin.let' call
              // Inline function 'kotlin.contracts.contract' call
              // Inline function 'com.davidsnake.game.journey.JourneyGame.stoneTick.<anonymous>.<anonymous>' call
              var r = element.skin_1 === '' ? 0.9 : 1.6;
              var tmp_0;
              // Inline function 'kotlin.math.abs' call
              var x = element.get_px_kntnqn_k$() - nx;
              if (Math.abs(x) < (!(dx(element.dir_1) === 0) ? 0.9 : r)) {
                // Inline function 'kotlin.math.abs' call
                var x_0 = element.get_py_kntnqm_k$() - ny;
                tmp_0 = Math.abs(x_0) < (!(dx(element.dir_1) === 0) ? r : 0.9);
              } else {
                tmp_0 = false;
              }
              tmp = tmp_0;
            } else {
              tmp = false;
            }
            if (tmp) {
              tmp$ret$5 = element;
              break $l$block;
            }
          }
          tmp$ret$5 = null;
        }
        var wall = tmp$ret$5;
        var tmp$ret$7;
        $l$block_0: {
          // Inline function 'kotlin.collections.firstOrNull' call
          var tmp0_iterator_1 = $this.twins_1.iterator_jk1svi_k$();
          while (tmp0_iterator_1.hasNext_bitz1p_k$()) {
            var element_0 = tmp0_iterator_1.next_20eer_k$();
            // Inline function 'com.davidsnake.game.journey.JourneyGame.stoneTick.<anonymous>' call
            if (element_0.covers_x18rwc_k$(nx, ny, s.d_1)) {
              tmp$ret$7 = element_0;
              break $l$block_0;
            }
          }
          tmp$ret$7 = null;
        }
        var shield = tmp$ret$7;
        if (!(shield == null)) {
          clang($this, shield, s.d_1);
          s.done_1 = true;
          continue $l$loop_6;
        }
        var tmp$ret$9;
        $l$block_1: {
          // Inline function 'kotlin.collections.firstOrNull' call
          var tmp0_iterator_2 = $this.sauls_1.iterator_jk1svi_k$();
          while (tmp0_iterator_2.hasNext_bitz1p_k$()) {
            var element_1 = tmp0_iterator_2.next_20eer_k$();
            // Inline function 'com.davidsnake.game.journey.JourneyGame.stoneTick.<anonymous>' call
            if (((element_1.hitAt_1 < 0 ? element_1.tower_1 == null : false) ? element_1.lane_1.sx_1 === nx : false) ? element_1.lane_1.sy_1 === ny : false) {
              tmp$ret$9 = element_1;
              break $l$block_1;
            }
          }
          tmp$ret$9 = null;
        }
        var saul = tmp$ret$9;
        var wool = sheepOn($this, nx, ny);
        if (!(wall == null)) {
          if (!(wall.ch_1 == null)) {
            wall.hit_1 = wall.hit_1 + 1 | 0;
            wall.hitAt_1 = $this.now_1;
            if (wall.hit_1 >= wall.hits_1) {
              wall.on_1 = true;
              wall.onAt_1 = $this.now_1;
              var tmp3_iterator = $this.twins_1.iterator_jk1svi_k$();
              while (tmp3_iterator.hasNext_bitz1p_k$()) {
                var t_0 = tmp3_iterator.next_20eer_k$();
                if (t_0.shield_1 >= 0)
                  t_0.gone_1 = true;
              }
              emit$default($this, 'felled', wall.get_px_kntnqn_k$(), wall.get_py_kntnqm_k$(), wall.ch_1.name_1);
            } else {
              emit($this, 'reels', wall.get_px_kntnqn_k$(), wall.get_py_kntnqm_k$(), wall.ch_1.name_1, wall.hit_1);
            }
          } else {
            var tmp_1 = wall;
            var tmp_2 = $this.now_1;
            tmp_1.downUntil_1 = tmp_2 + 540 | 0;
          }
          var tmp4_safe_receiver = wall.saul_1;
          if (tmp4_safe_receiver == null)
            null;
          else {
            // Inline function 'kotlin.let' call
            // Inline function 'kotlin.contracts.contract' call
            tmp4_safe_receiver.gone_1 = true;
          }
          wall.saul_1 = null;
          emit$default($this, 'dazed', wall.get_px_kntnqn_k$(), wall.get_py_kntnqm_k$());
          s.done_1 = true;
          continue $l$loop_6;
        }
        if (!(t == null) ? t.get_rings_ixzd3u_k$() : false) {
          strike($this, t);
          if (!t.rope_1 ? true : $this.map_1.at_iibvv1_k$(nx, ny) === get_SOLID()) {
            s.done_1 = true;
            continue $l$loop_6;
          }
        }
        if (!(saul == null)) {
          saul.hitAt_1 = $this.now_1;
          var tmp_3 = $this;
          // Inline function 'kotlin.math.max' call
          var a = $this.attackWait_1;
          tmp_3.attackWait_1 = Math.max(a, 1600);
          emit$default($this, 'dazed', nx, ny);
          s.done_1 = true;
          continue $l$loop_6;
        }
        if (!(wool == null)) {
          inWool($this, wool, 'stone', s.d_1);
          s.done_1 = true;
          continue $l$loop_6;
        }
        var tmp$ret$12;
        $l$block_3: {
          // Inline function 'kotlin.collections.any' call
          var this_0 = $this.towers_1;
          var tmp_4;
          if (isInterface(this_0, Collection)) {
            tmp_4 = this_0.isEmpty_y1axqb_k$();
          } else {
            tmp_4 = false;
          }
          if (tmp_4) {
            tmp$ret$12 = false;
            break $l$block_3;
          }
          var tmp0_iterator_3 = this_0.iterator_jk1svi_k$();
          while (tmp0_iterator_3.hasNext_bitz1p_k$()) {
            var element_2 = tmp0_iterator_3.next_20eer_k$();
            // Inline function 'com.davidsnake.game.journey.JourneyGame.stoneTick.<anonymous>' call
            var tmp_5;
            var tmp_6;
            if (!element_2.on_1 ? !(element_2.skin_1 === '') : false) {
              // Inline function 'kotlin.math.abs' call
              var x_1 = element_2.get_px_kntnqn_k$() - nx;
              tmp_6 = Math.abs(x_1) < 0.9;
            } else {
              tmp_6 = false;
            }
            if (tmp_6) {
              // Inline function 'kotlin.math.abs' call
              var x_2 = element_2.get_py_kntnqm_k$() - ny;
              tmp_5 = Math.abs(x_2) < 2.7;
            } else {
              tmp_5 = false;
            }
            if (tmp_5) {
              tmp$ret$12 = true;
              break $l$block_3;
            }
          }
          tmp$ret$12 = false;
        }
        if (tmp$ret$12) {
          emit($this, 'clang', s.x_1 + 0.45 * dx(s.d_1), s.y_1 + 0.45 * dy(s.d_1), 'armour', s.d_1);
          s.done_1 = true;
          continue $l$loop_6;
        }
        if (i < 0 ? true : !flies($this, nx, ny)) {
          emit$default($this, 'clack', s.x_1 + 0.45 * dx(s.d_1), s.y_1 + 0.45 * dy(s.d_1));
          s.done_1 = true;
          continue $l$loop_6;
        }
      }
      s.k_1 = s.k_1 + 1 | 0;
      if (s.k_1 < 9)
        continue $l$loop_6;
      s.k_1 = 0;
      s.x_1 = s.x_1 + dx(s.d_1) | 0;
      s.y_1 = s.y_1 + dy(s.d_1) | 0;
      var tmp8_safe_receiver = $this.portalAt_1.get_wei43m_k$(id($this, s.x_1, s.y_1));
      if (tmp8_safe_receiver == null)
        null;
      else {
        // Inline function 'kotlin.let' call
        // Inline function 'kotlin.contracts.contract' call
        s.x_1 = tmp8_safe_receiver.get_other_iwivon_k$().x_1;
        s.y_1 = tmp8_safe_receiver.get_other_iwivon_k$().y_1;
        emit$default($this, 'stoneOut', s.x_1, s.y_1, tmp8_safe_receiver.color_1);
      }
    }
    removeAll($this.stones_1, JourneyGame$stoneTick$lambda);
  }
  function beginBehind($this, r, withNotes, rests) {
    var tmp0_iterator = $this.lamps_1.iterator_jk1svi_k$();
    while (tmp0_iterator.hasNext_bitz1p_k$()) {
      var o = tmp0_iterator.next_20eer_k$();
      if ($this.goalAt_ichqze_k$(o.x_1, o.y_1) >= $this.goalAt_ichqze_k$(r.ex_1, r.ey_1)) {
        o.lit_1 = true;
        o.litAt_1 = -9999;
      }
    }
    var tmp$ret$1;
    $l$block: {
      // Inline function 'kotlin.collections.firstOrNull' call
      var tmp0_iterator_0 = numberRangeToNumber(0, 3).iterator_jk1svi_k$();
      while (tmp0_iterator_0.hasNext_bitz1p_k$()) {
        var element = tmp0_iterator_0.next_20eer_k$();
        // Inline function 'com.davidsnake.game.journey.JourneyGame.beginBehind.<anonymous>' call
        var containsUpper = $this.goalAt_ichqze_k$(r.ex_1, r.ey_1);
        var containsArg = $this.goalAt_ichqze_k$(r.ex_1 + dx(element) | 0, r.ey_1 + dy(element) | 0);
        if (0 <= containsArg ? containsArg < containsUpper : false) {
          tmp$ret$1 = element;
          break $l$block;
        }
      }
      tmp$ret$1 = null;
    }
    var tmp1_elvis_lhs = tmp$ret$1;
    var on = tmp1_elvis_lhs == null ? r.dir_1 : tmp1_elvis_lhs;
    putDavid($this, r.ex_1, r.ey_1, on, withNotes >= 0 ? withNotes : 5);
    $this.room_1 = null;
    opened($this);
    $this.room_1 = r;
    r.seen_1 = true;
    $this.state_1 = rests ? State_WAIT_getInstance() : State_PLAY_getInstance();
    var g0 = $this.goalAt_ichqze_k$($this.startX_1, $this.startY_1);
    if (g0 > 0) {
      var tmp = $this;
      // Inline function 'kotlin.math.max' call
      var b = 1 - $this.goalAt_ichqze_k$($this.get_ox_kntnri_k$(), $this.get_oy_kntnrh_k$()) / g0;
      tmp.far_1 = Math.max(0.0, b);
    }
    asTheyStand($this);
    $this.camera_1.jump_yhukim_k$();
  }
  function opened($this) {
    $this.revealAt_1 = -100000;
    if (!($this.harpRoom_1 == null)) {
      $this.harpRoom_1 = null;
      // Inline function 'kotlin.let' call
      // Inline function 'kotlin.contracts.contract' call
      var it = $this.gates_1.get_c1px32_k$(0);
      it.latched_1 = true;
      it.target_1 = true;
      it.open_1 = 1.0;
      it.filled_1 = it.need_1;
    }
    var tmp0_iterator = $this.gates_1.iterator_jk1svi_k$();
    while (tmp0_iterator.hasNext_bitz1p_k$()) {
      var g = tmp0_iterator.next_20eer_k$();
      if (!g.not_1 ? passed($this, g.x0__1, g.y0__1, g.x1__1, g.y1__1) : false) {
        g.latched_1 = true;
        g.target_1 = true;
        g.open_1 = 1.0;
        if (g.need_1 > 0)
          g.filled_1 = g.need_1;
      }
    }
    var tmp1_iterator = $this.bridges_1.iterator_jk1svi_k$();
    while (tmp1_iterator.hasNext_bitz1p_k$()) {
      var b = tmp1_iterator.next_20eer_k$();
      if (passed($this, b.x0__1, b.y0__1, b.x1__1, b.y1__1)) {
        b.latched_1 = true;
        b.out_1 = b.len_1;
      }
    }
    // Inline function 'kotlin.collections.map' call
    // Inline function 'kotlin.collections.filter' call
    // Inline function 'kotlin.collections.filterTo' call
    var this_0 = $this.gates_1;
    var destination = ArrayList_init_$Create$();
    var tmp0_iterator_0 = this_0.iterator_jk1svi_k$();
    while (tmp0_iterator_0.hasNext_bitz1p_k$()) {
      var element = tmp0_iterator_0.next_20eer_k$();
      // Inline function 'com.davidsnake.game.journey.JourneyGame.opened.<anonymous>' call
      if (element.latched_1 ? !(element.ch_1 == null) : false) {
        destination.add_utx5q5_k$(element);
      }
    }
    // Inline function 'kotlin.collections.mapTo' call
    var destination_0 = ArrayList_init_$Create$_0(collectionSizeOrDefault(destination, 10));
    var tmp0_iterator_1 = destination.iterator_jk1svi_k$();
    while (tmp0_iterator_1.hasNext_bitz1p_k$()) {
      var item = tmp0_iterator_1.next_20eer_k$();
      // Inline function 'com.davidsnake.game.journey.JourneyGame.opened.<anonymous>' call
      var tmp$ret$4 = ensureNotNull(item.ch_1);
      destination_0.add_utx5q5_k$(tmp$ret$4);
    }
    var tmp = destination_0;
    // Inline function 'kotlin.collections.map' call
    // Inline function 'kotlin.collections.filter' call
    // Inline function 'kotlin.collections.filterTo' call
    var this_1 = $this.bridges_1;
    var destination_1 = ArrayList_init_$Create$();
    var tmp0_iterator_2 = this_1.iterator_jk1svi_k$();
    while (tmp0_iterator_2.hasNext_bitz1p_k$()) {
      var element_0 = tmp0_iterator_2.next_20eer_k$();
      // Inline function 'com.davidsnake.game.journey.JourneyGame.opened.<anonymous>' call
      if (element_0.latched_1) {
        destination_1.add_utx5q5_k$(element_0);
      }
    }
    // Inline function 'kotlin.collections.mapTo' call
    var destination_2 = ArrayList_init_$Create$_0(collectionSizeOrDefault(destination_1, 10));
    var tmp0_iterator_3 = destination_1.iterator_jk1svi_k$();
    while (tmp0_iterator_3.hasNext_bitz1p_k$()) {
      var item_0 = tmp0_iterator_3.next_20eer_k$();
      // Inline function 'com.davidsnake.game.journey.JourneyGame.opened.<anonymous>' call
      var tmp$ret$10 = item_0.ch_1;
      destination_2.add_utx5q5_k$(tmp$ret$10);
    }
    var tmp2_iterator = distinct(plus(tmp, destination_2)).iterator_jk1svi_k$();
    while (tmp2_iterator.hasNext_bitz1p_k$()) {
      var c = tmp2_iterator.next_20eer_k$();
      settle($this, c);
      var tmp3_iterator = c.sources_1.iterator_jk1svi_k$();
      while (tmp3_iterator.hasNext_bitz1p_k$()) {
        var q = tmp3_iterator.next_20eer_k$();
        if (q instanceof Tower) {
          q.on_1 = true;
          q.hit_1 = q.hits_1;
          q.onAt_1 = -9999;
        } else {
          if (q instanceof Laps) {
            q.on_1 = true;
            q.done_1 = q.need_1;
            q.onAt_1 = -9999;
          } else {
            var tmp_0;
            if (isInterface(q, Timed)) {
              tmp_0 = q.get_on_kntnrs_k$();
            } else {
              tmp_0 = false;
            }
            if (tmp_0) {
              q.set_onAt_cc49zb_k$(-9999);
            }
          }
        }
      }
    }
    var tmp4_iterator = $this.twins_1.iterator_jk1svi_k$();
    while (tmp4_iterator.hasNext_bitz1p_k$()) {
      var t = tmp4_iterator.next_20eer_k$();
      var tmp_1;
      if (t.shield_1 >= 0) {
        var tmp$ret$13;
        $l$block_0: {
          // Inline function 'kotlin.collections.any' call
          var this_2 = $this.towers_1;
          var tmp_2;
          if (isInterface(this_2, Collection)) {
            tmp_2 = this_2.isEmpty_y1axqb_k$();
          } else {
            tmp_2 = false;
          }
          if (tmp_2) {
            tmp$ret$13 = false;
            break $l$block_0;
          }
          var tmp0_iterator_4 = this_2.iterator_jk1svi_k$();
          while (tmp0_iterator_4.hasNext_bitz1p_k$()) {
            var element_1 = tmp0_iterator_4.next_20eer_k$();
            // Inline function 'com.davidsnake.game.journey.JourneyGame.opened.<anonymous>' call
            var tmp_3;
            if (element_1.on_1) {
              var tmp0_safe_receiver = t.room_1;
              tmp_3 = (tmp0_safe_receiver == null ? null : tmp0_safe_receiver.has_b7tqee_k$(element_1.ax0__1, element_1.ay0__1)) === true;
            } else {
              tmp_3 = false;
            }
            if (tmp_3) {
              tmp$ret$13 = true;
              break $l$block_0;
            }
          }
          tmp$ret$13 = false;
        }
        tmp_1 = tmp$ret$13;
      } else {
        tmp_1 = false;
      }
      if (tmp_1)
        t.gone_1 = true;
    }
  }
  function passed($this, x0, y0, x1, y1) {
    var tmp;
    var tmp$ret$0;
    $l$block_0: {
      // Inline function 'kotlin.collections.none' call
      var this_0 = $this.rooms_1;
      var tmp_0;
      if (isInterface(this_0, Collection)) {
        tmp_0 = this_0.isEmpty_y1axqb_k$();
      } else {
        tmp_0 = false;
      }
      if (tmp_0) {
        tmp$ret$0 = true;
        break $l$block_0;
      }
      var tmp0_iterator = this_0.iterator_jk1svi_k$();
      while (tmp0_iterator.hasNext_bitz1p_k$()) {
        var element = tmp0_iterator.next_20eer_k$();
        // Inline function 'com.davidsnake.game.journey.JourneyGame.passed.<anonymous>' call
        if (element === $this.room_1 ? element.has_b7tqee_k$(x0, y0) : false) {
          tmp$ret$0 = false;
          break $l$block_0;
        }
      }
      tmp$ret$0 = true;
    }
    if (tmp$ret$0) {
      var tmp$ret$2;
      $l$block_4: {
        // Inline function 'kotlin.collections.any' call
        var this_1 = numberRangeToNumber(y0, y1);
        var tmp_1;
        if (isInterface(this_1, Collection)) {
          tmp_1 = this_1.isEmpty_y1axqb_k$();
        } else {
          tmp_1 = false;
        }
        if (tmp_1) {
          tmp$ret$2 = false;
          break $l$block_4;
        }
        var tmp0_iterator_0 = this_1.iterator_jk1svi_k$();
        while (tmp0_iterator_0.hasNext_bitz1p_k$()) {
          var element_0 = tmp0_iterator_0.next_20eer_k$();
          // Inline function 'com.davidsnake.game.journey.JourneyGame.passed.<anonymous>' call
          var tmp$ret$3;
          $l$block_3: {
            // Inline function 'kotlin.collections.any' call
            var this_2 = numberRangeToNumber(x0, x1);
            var tmp_2;
            if (isInterface(this_2, Collection)) {
              tmp_2 = this_2.isEmpty_y1axqb_k$();
            } else {
              tmp_2 = false;
            }
            if (tmp_2) {
              tmp$ret$3 = false;
              break $l$block_3;
            }
            var tmp0_iterator_1 = this_2.iterator_jk1svi_k$();
            while (tmp0_iterator_1.hasNext_bitz1p_k$()) {
              var element_1 = tmp0_iterator_1.next_20eer_k$();
              // Inline function 'com.davidsnake.game.journey.JourneyGame.passed.<anonymous>.<anonymous>' call
              if ($this.goalAt_ichqze_k$(element_1, element_0) > $this.goalAt_ichqze_k$($this.get_ox_kntnri_k$(), $this.get_oy_kntnrh_k$())) {
                tmp$ret$3 = true;
                break $l$block_3;
              }
            }
            tmp$ret$3 = false;
          }
          if (tmp$ret$3) {
            tmp$ret$2 = true;
            break $l$block_4;
          }
        }
        tmp$ret$2 = false;
      }
      tmp = tmp$ret$2;
    } else {
      tmp = false;
    }
    return tmp;
  }
  function runsRound$his(this$0, a, b) {
    return (!(this$0.trS_1[a] === this$0.trS_1[b]) ? (this$0.trX_1[b] - this$0.trX_1[a] | 0) === dx(this$0.dir_1) : false) ? (this$0.trY_1[b] - this$0.trY_1[a] | 0) === dy(this$0.dir_1) : false;
  }
  function outside$_anonymous_$see_9au319(this$0, $out, q, x, y) {
    if ((!this$0.map_1.inside_c6756s_k$(x, y) ? true : this$0.map_1.at_iibvv1_k$(x, y) === get_FLOOR()) ? true : $out[id(this$0, x, y)])
      return Unit_instance;
    $out[id(this$0, x, y)] = true;
    q.addLast_gaaijb_k$(id(this$0, x, y));
  }
  function fair$hit(lanes, ny, nx, at, to, from) {
    var inductionVariable = 0;
    var last = lanes.get_size_woubt6_k$() - 1 | 0;
    if (inductionVariable <= last)
      $l$loop_1: do {
        var i = inductionVariable;
        inductionVariable = inductionVariable + 1 | 0;
        var la = lanes.get_c1px32_k$(i);
        var tmp;
        if (!(dx(la.d_1) === 0)) {
          if (!(ny._v === la.sy_1))
            continue $l$loop_1;
          tmp = imul(nx._v - la.sx_1 | 0, dx(la.d_1));
        } else {
          if (!(nx._v === la.sx_1))
            continue $l$loop_1;
          tmp = imul(ny._v - la.sy_1 | 0, dy(la.d_1));
        }
        var k = tmp;
        if (k < 1 ? true : k > la.len_1)
          continue $l$loop_1;
        var a0 = (at.get_c1px32_k$(i) + imul(k, 9) | 0) - 10 | 0;
        if (a0 < to ? (a0 + 20 | 0) > from : false)
          return true;
      }
       while (inductionVariable <= last);
    return false;
  }
  function JourneyGame$crowned$1$1(this$0) {
    this.this$0__1 = this$0;
  }
  protoOf(JourneyGame$crowned$1$1).get_on_kntnrs_k$ = function () {
    return this.this$0__1.state_1.equals(State_WON_getInstance());
  };
  protoOf(JourneyGame$crowned$1$1).get_onAt_woru7v_k$ = function () {
    return this.this$0__1.wonAt_1;
  };
  function JourneyGame$sunny$1$1(this$0) {
    this.this$0__1 = this$0;
  }
  protoOf(JourneyGame$sunny$1$1).get_on_kntnrs_k$ = function () {
    return this.this$0__1.get_stopped_twbk0s_k$();
  };
  protoOf(JourneyGame$sunny$1$1).get_onAt_woru7v_k$ = function () {
    var tmp$ret$0;
    $l$block: {
      // Inline function 'kotlin.collections.maxOfOrNull' call
      var iterator = this.this$0__1.suns_1.iterator_jk1svi_k$();
      if (!iterator.hasNext_bitz1p_k$()) {
        tmp$ret$0 = null;
        break $l$block;
      }
      // Inline function 'com.davidsnake.game.journey.<no name provided>.<get-onAt>.<anonymous>' call
      var maxValue = iterator.next_20eer_k$().onAt_1;
      while (iterator.hasNext_bitz1p_k$()) {
        // Inline function 'com.davidsnake.game.journey.<no name provided>.<get-onAt>.<anonymous>' call
        var v = iterator.next_20eer_k$().onAt_1;
        if (compareTo(maxValue, v) < 0) {
          maxValue = v;
        }
      }
      tmp$ret$0 = maxValue;
    }
    var tmp0_elvis_lhs = tmp$ret$0;
    return tmp0_elvis_lhs == null ? -9999 : tmp0_elvis_lhs;
  };
  function JourneyGame$getUp$lambda($r) {
    return function (x, y) {
      return $r.has_b7tqee_k$(x, y);
    };
  }
  function JourneyGame$getUp$lambda_0($z) {
    return function (x, _anonymous_parameter_1__qggqgd) {
      var containsLower = $z.x0__1;
      var containsUpper = $z.x0__1 + $z.w_1 | 0;
      return containsLower <= x ? x < containsUpper : false;
    };
  }
  function JourneyGame$spearTick$lambda(it) {
    return it.gone_1;
  }
  function JourneyGame$spearTick$lambda_0(it) {
    return it.done_1;
  }
  function JourneyGame$stoneTick$lambda(it) {
    return it.done_1;
  }
  function State_WAIT_getInstance() {
    State_initEntries();
    return State_WAIT_instance;
  }
  function State_PLAY_getInstance() {
    State_initEntries();
    return State_PLAY_instance;
  }
  function State_FALLEN_getInstance() {
    State_initEntries();
    return State_FALLEN_instance;
  }
  function State_WON_getInstance() {
    State_initEntries();
    return State_WON_instance;
  }
  function State_OVER_getInstance() {
    State_initEntries();
    return State_OVER_instance;
  }
  function JourneyGame(map, seed, viewW, viewH) {
    this.map_1 = map;
    this.seed_1 = seed;
    this.viewW_1 = viewW;
    this.viewH_1 = viewH;
    this.how_1 = Companion_getInstance_22().STANDARD_1;
    this.rng_1 = Random_0(this.seed_1);
    this.state_1 = State_WAIT_getInstance();
    this.now_1 = 0;
    this.ticks_1 = 0;
    this.events_1 = ArrayList_init_$Create$();
    this.channels_1 = LinkedHashMap_init_$Create$();
    this.buttons_1 = ArrayList_init_$Create$();
    this.plates_1 = ArrayList_init_$Create$();
    this.gates_1 = ArrayList_init_$Create$();
    this.bridges_1 = ArrayList_init_$Create$();
    this.sheep_1 = ArrayList_init_$Create$();
    this.harps_1 = ArrayList_init_$Create$();
    this.lamps_1 = ArrayList_init_$Create$();
    this.portals_1 = ArrayList_init_$Create$();
    this.targets_1 = ArrayList_init_$Create$();
    this.stars_1 = ArrayList_init_$Create$();
    this.towers_1 = ArrayList_init_$Create$();
    this.seas_1 = ArrayList_init_$Create$();
    this.attacks_1 = ArrayList_init_$Create$();
    this.rooms_1 = ArrayList_init_$Create$();
    this.views_1 = ArrayList_init_$Create$();
    this.slings_1 = ArrayList_init_$Create$();
    this.stones_1 = ArrayList_init_$Create$();
    this.twins_1 = ArrayList_init_$Create$();
    this.suns_1 = ArrayList_init_$Create$();
    this.laps_1 = ArrayList_init_$Create$();
    this.darks_1 = ArrayList_init_$Create$();
    this.gaps_1 = ArrayList_init_$Create$();
    this.harpRoom_1 = null;
    this.seat_1 = null;
    this.crownX_1 = -1;
    this.crownY_1 = -1;
    this.startX_1 = 0;
    this.startY_1 = 0;
    this.startDir_1 = get_UP();
    this.gateAt_1 = HashMap_init_$Create$();
    this.bridgeAt_1 = HashMap_init_$Create$();
    this.buttonAt_1 = HashMap_init_$Create$();
    this.portalAt_1 = HashMap_init_$Create$();
    this.targetAt_1 = HashMap_init_$Create$();
    this.seaAt_1 = HashMap_init_$Create$();
    this.harpAt_1 = HashMap_init_$Create$();
    var tmp = this;
    // Inline function 'kotlin.also' call
    var this_0 = new Channel('crown');
    // Inline function 'kotlin.contracts.contract' call
    // Inline function 'com.davidsnake.game.journey.JourneyGame.crowned.<anonymous>' call
    this_0.sources_1.add_utx5q5_k$(new JourneyGame$crowned$1$1(this));
    tmp.crowned_1 = this_0;
    var tmp_0 = this;
    // Inline function 'kotlin.also' call
    var this_1 = new Channel('sun');
    // Inline function 'kotlin.contracts.contract' call
    // Inline function 'com.davidsnake.game.journey.JourneyGame.sunny.<anonymous>' call
    this_1.sources_1.add_utx5q5_k$(new JourneyGame$sunny$1$1(this));
    tmp_0.sunny_1 = this_1;
    var portalWaiting = HashMap_init_$Create$();
    var tmp$ret$5;
    $l$block_0: {
      // Inline function 'kotlin.collections.minByOrNull' call
      // Inline function 'kotlin.collections.filter' call
      // Inline function 'kotlin.collections.filterTo' call
      var this_2 = get_indices(this.map_1.tile_1);
      var destination = ArrayList_init_$Create$();
      var tmp0_iterator = this_2.iterator_jk1svi_k$();
      while (tmp0_iterator.hasNext_bitz1p_k$()) {
        var element = tmp0_iterator.next_20eer_k$();
        // Inline function 'com.davidsnake.game.journey.JourneyGame.<anonymous>' call
        if (this.map_1.tile_1[element] === get_FLOOR()) {
          destination.add_utx5q5_k$(element);
        }
      }
      var iterator = destination.iterator_jk1svi_k$();
      if (!iterator.hasNext_bitz1p_k$()) {
        tmp$ret$5 = null;
        break $l$block_0;
      }
      var minElem = iterator.next_20eer_k$();
      if (!iterator.hasNext_bitz1p_k$()) {
        tmp$ret$5 = minElem;
        break $l$block_0;
      }
      // Inline function 'com.davidsnake.game.journey.JourneyGame.<anonymous>' call
      var minValue = minElem % this.map_1.w_1 | 0;
      do {
        var e = iterator.next_20eer_k$();
        // Inline function 'com.davidsnake.game.journey.JourneyGame.<anonymous>' call
        var v = e % this.map_1.w_1 | 0;
        if (compareTo(minValue, v) > 0) {
          minElem = e;
          minValue = v;
        }
      }
       while (iterator.hasNext_bitz1p_k$());
      tmp$ret$5 = minElem;
    }
    var tmp0_safe_receiver = tmp$ret$5;
    if (tmp0_safe_receiver == null)
      null;
    else {
      // Inline function 'kotlin.let' call
      // Inline function 'kotlin.contracts.contract' call
      // Inline function 'kotlin.collections.filter' call
      // Inline function 'kotlin.collections.filterTo' call
      var this_3 = until(0, this.map_1.h_1);
      var destination_0 = ArrayList_init_$Create$();
      var tmp0_iterator_0 = this_3.iterator_jk1svi_k$();
      while (tmp0_iterator_0.hasNext_bitz1p_k$()) {
        var element_0 = tmp0_iterator_0.next_20eer_k$();
        // Inline function 'com.davidsnake.game.journey.JourneyGame.<anonymous>.<anonymous>' call
        if (this.map_1.at_iibvv1_k$(tmp0_safe_receiver % this.map_1.w_1 | 0, element_0) === get_FLOOR() ? element_0 >= (tmp0_safe_receiver / this.map_1.w_1 | 0) : false) {
          destination_0.add_utx5q5_k$(element_0);
        }
      }
      var column = destination_0;
      this.startX_1 = tmp0_safe_receiver % this.map_1.w_1 | 0;
      var tmp_1 = this;
      // Inline function 'kotlin.comparisons.minOf' call
      var a = column.get_size_woubt6_k$() - 1 | 0;
      var tmp$ret$11 = Math.min(a, 1);
      tmp_1.startY_1 = column.get_c1px32_k$(tmp$ret$11);
      this.startDir_1 = get_RIGHT();
    }
    var tmp1_iterator = this.map_1.specs_1.iterator_jk1svi_k$();
    while (tmp1_iterator.hasNext_bitz1p_k$()) {
      var s = tmp1_iterator.next_20eer_k$();
      switch (s.kind_1) {
        case 'start':
          this.startX_1 = s.cx_aasb0d_k$(0);
          this.startY_1 = s.cy_9yoela_k$(1);
          this.startDir_1 = indexOf_1('URDL', s.args_1.get_c1px32_k$(2));
          break;
        case 'harproom':
          this.harpRoom_1 = new HarpRoom(s.cx_aasb0d_k$(0), s.cy_9yoela_k$(1), s.cx_aasb0d_k$(2), s.cy_9yoela_k$(3));
          break;
        case 'harp':
          addHarp(this, new Harp(s.cx_aasb0d_k$(0), s.cy_9yoela_k$(1)));
          break;
        case 'button':
          // Inline function 'kotlin.also' call

          var this_4 = new Button(s.cx_aasb0d_k$(1), s.cy_9yoela_k$(2), channel(this, s), numberToInt(s.num_9cuaqa_k$('hold', 0.0) * 200), s.toX_mvo0vv_k$(1), s.toY_n7rxay_k$(2));
          // Inline function 'kotlin.contracts.contract' call

          // Inline function 'com.davidsnake.game.journey.JourneyGame.<anonymous>' call

          this.buttons_1.add_utx5q5_k$(this_4);
          this_4.ch_1.sources_1.add_utx5q5_k$(this_4);
          // Inline function 'com.davidsnake.game.journey.JourneyGame.each' call

          var inductionVariable = this_4.get_y_1mhr68_k$();
          var last = this_4.get_y1_kntnkv_k$();
          if (inductionVariable <= last)
            do {
              var y = inductionVariable;
              inductionVariable = inductionVariable + 1 | 0;
              var inductionVariable_0 = this_4.get_x_1mhr67_k$();
              var last_0 = this_4.get_x1_kntnlq_k$();
              if (inductionVariable_0 <= last_0)
                do {
                  var x = inductionVariable_0;
                  inductionVariable_0 = inductionVariable_0 + 1 | 0;
                  // Inline function 'com.davidsnake.game.journey.JourneyGame.<anonymous>.<anonymous>' call
                  var c = id(this, x, y);
                  // Inline function 'kotlin.collections.set' call
                  this.buttonAt_1.put_4fpzoq_k$(c, this_4);
                }
                 while (!(x === last_0));
            }
             while (!(y === last));
          break;
        case 'plate':
          // Inline function 'kotlin.also' call

          var this_5 = new Plate(s.cx_aasb0d_k$(1), s.cy_9yoela_k$(2), channel(this, s), s.toX_mvo0vv_k$(1), s.toY_n7rxay_k$(2));
          // Inline function 'kotlin.contracts.contract' call

          // Inline function 'com.davidsnake.game.journey.JourneyGame.<anonymous>' call

          this.plates_1.add_utx5q5_k$(this_5);
          this_5.ch_1.sources_1.add_utx5q5_k$(this_5);
          break;
        case 'gate':
          addGate(this, new Gate(s.cx_aasb0d_k$(1), s.cy_9yoela_k$(2), s.cx_aasb0d_k$(3), s.cy_9yoela_k$(4), channel(this, s), 0, s.has_5057c0_k$('h') ? false : s.has_5057c0_k$('v') ? true : s.int_hxmlc9_k$(1) === s.int_hxmlc9_k$(3), s.has_5057c0_k$('not'), s.has_5057c0_k$('wall'), s.has_5057c0_k$('bare')));
          break;
        case 'sockets':
          addGate(this, new Gate(s.cx_aasb0d_k$(1), s.cy_9yoela_k$(2), s.cx_aasb0d_k$(3), s.cy_9yoela_k$(4), null, s.int_hxmlc9_k$(0), s.has_5057c0_k$('h') ? false : s.has_5057c0_k$('v') ? true : s.int_hxmlc9_k$(1) === s.int_hxmlc9_k$(3)));
          break;
        case 'bridge':
          // Inline function 'kotlin.also' call

          var this_6 = new Bridge(s.cx_aasb0d_k$(1), s.cy_9yoela_k$(2), s.cx_aasb0d_k$(3), s.cy_9yoela_k$(4), indexOf_1('URDL', s.args_1.get_c1px32_k$(5)), channel(this, s), s.has_5057c0_k$('bare'));
          // Inline function 'kotlin.contracts.contract' call

          // Inline function 'com.davidsnake.game.journey.JourneyGame.<anonymous>' call

          this.bridges_1.add_utx5q5_k$(this_6);
          var inductionVariable_1 = this_6.y0__1;
          var last_1 = this_6.y1__1;
          if (inductionVariable_1 <= last_1)
            do {
              var y_0 = inductionVariable_1;
              inductionVariable_1 = inductionVariable_1 + 1 | 0;
              var inductionVariable_2 = this_6.x0__1;
              var last_2 = this_6.x1__1;
              if (inductionVariable_2 <= last_2)
                do {
                  var x_0 = inductionVariable_2;
                  inductionVariable_2 = inductionVariable_2 + 1 | 0;
                  // Inline function 'kotlin.collections.set' call
                  var this_7 = this.bridgeAt_1;
                  var key = id(this, x_0, y_0);
                  this_7.put_4fpzoq_k$(key, this_6);
                }
                 while (!(x_0 === last_2));
            }
             while (!(y_0 === last_1));
          break;
        case 'sheep':
          var tmp_2 = s.cx_aasb0d_k$(0);
          var tmp_3 = s.cy_9yoela_k$(1);
          this.sheep_1.add_utx5q5_k$(new Sheep(tmp_2, tmp_3, numberToInt(s.num_9cuaqa_k$('patience', 900 / 200.0) * 200)));
          break;
        case 'gong':
        case 'rope':
          // Inline function 'kotlin.also' call

          var this_8 = new Target(s.cx_aasb0d_k$(1), s.cy_9yoela_k$(2), channel(this, s), s.kind_1 === 'rope', s.has_5057c0_k$('v'), numberToInt(s.num_9cuaqa_k$('hold', 0.0) * 200), s.toX_mvo0vv_k$(1), s.toY_n7rxay_k$(2));
          // Inline function 'kotlin.contracts.contract' call

          // Inline function 'com.davidsnake.game.journey.JourneyGame.<anonymous>' call

          this.targets_1.add_utx5q5_k$(this_8);
          this_8.ch_1.sources_1.add_utx5q5_k$(this_8);
          // Inline function 'com.davidsnake.game.journey.JourneyGame.each' call

          var inductionVariable_3 = this_8.get_y_1mhr68_k$();
          var last_3 = this_8.get_y1_kntnkv_k$();
          if (inductionVariable_3 <= last_3)
            do {
              var y_1 = inductionVariable_3;
              inductionVariable_3 = inductionVariable_3 + 1 | 0;
              var inductionVariable_4 = this_8.get_x_1mhr67_k$();
              var last_4 = this_8.get_x1_kntnlq_k$();
              if (inductionVariable_4 <= last_4)
                do {
                  var x_1 = inductionVariable_4;
                  inductionVariable_4 = inductionVariable_4 + 1 | 0;
                  // Inline function 'com.davidsnake.game.journey.JourneyGame.<anonymous>.<anonymous>' call
                  var c_0 = id(this, x_1, y_1);
                  // Inline function 'kotlin.collections.set' call
                  this.targetAt_1.put_4fpzoq_k$(c_0, this_8);
                }
                 while (!(x_1 === last_4));
            }
             while (!(y_1 === last_3));
          break;
        case 'star':
          // Inline function 'kotlin.also' call

          var this_9 = new Star(s.cx_aasb0d_k$(1), s.cy_9yoela_k$(2), channel(this, s), this.stars_1.get_size_woubt6_k$());
          // Inline function 'kotlin.contracts.contract' call

          // Inline function 'com.davidsnake.game.journey.JourneyGame.<anonymous>' call

          this.stars_1.add_utx5q5_k$(this_9);
          this_9.ch_1.sources_1.add_utx5q5_k$(this_9);
          break;
        case 'tower':
          // Inline function 'kotlin.also' call

          var tmp_4 = s.cx_aasb0d_k$(0);
          var tmp_5 = s.cy_9yoela_k$(1);
          var tmp_6 = s.cx_aasb0d_k$(2);
          var tmp_7 = s.cy_9yoela_k$(3);
          var tmp_8 = indexOf_1('URDL', s.args_1.get_c1px32_k$(4));
          var tmp_9 = s.cx_aasb0d_k$(5);
          var tmp_10 = s.cy_9yoela_k$(6);
          var tmp_11 = s.cx_aasb0d_k$(7);
          var tmp_12 = s.cy_9yoela_k$(8);
          var tmp3_safe_receiver = s.opts_1.get_wei43m_k$('felled');
          var tmp_13;
          if (tmp3_safe_receiver == null) {
            tmp_13 = null;
          } else {
            // Inline function 'kotlin.let' call
            // Inline function 'kotlin.contracts.contract' call
            // Inline function 'com.davidsnake.game.journey.JourneyGame.<anonymous>' call
            // Inline function 'kotlin.collections.getOrPut' call
            var this_10 = this.channels_1;
            var key_0 = s.zone_1.name_1 + '/' + tmp3_safe_receiver;
            var value = this_10.get_wei43m_k$(key_0);
            var tmp_14;
            if (value == null) {
              // Inline function 'com.davidsnake.game.journey.JourneyGame.<anonymous>.<anonymous>' call
              var answer = new Channel(tmp3_safe_receiver);
              this_10.put_4fpzoq_k$(key_0, answer);
              tmp_14 = answer;
            } else {
              tmp_14 = value;
            }
            tmp_13 = tmp_14;
          }

          var tmp_15 = tmp_13;
          var tmp4_elvis_lhs = s.opts_1.get_wei43m_k$('skin');
          var this_11 = new Tower(tmp_4, tmp_5, tmp_6, tmp_7, tmp_8, tmp_9, tmp_10, tmp_11, tmp_12, tmp_15, tmp4_elvis_lhs == null ? '' : tmp4_elvis_lhs, numberToInt(s.num_9cuaqa_k$('hits', 1.0)), s.num_9cuaqa_k$('calm', 0.0) > 0.0);
          // Inline function 'kotlin.contracts.contract' call

          // Inline function 'com.davidsnake.game.journey.JourneyGame.<anonymous>' call

          var tmp0_safe_receiver_0 = this_11.ch_1;
          var tmp1_safe_receiver = tmp0_safe_receiver_0 == null ? null : tmp0_safe_receiver_0.sources_1;
          if (tmp1_safe_receiver == null)
            null;
          else
            tmp1_safe_receiver.add_utx5q5_k$(this_11);
          this.towers_1.add_utx5q5_k$(this_11);
          break;
        case 'portal':
          // Inline function 'kotlin.also' call

          var this_12 = new Portal(s.cx_aasb0d_k$(1), s.cy_9yoela_k$(2), s.args_1.get_c1px32_k$(0));
          // Inline function 'kotlin.contracts.contract' call

          // Inline function 'com.davidsnake.game.journey.JourneyGame.<anonymous>' call

          this.portals_1.add_utx5q5_k$(this_12);
          // Inline function 'kotlin.collections.set' call

          var this_13 = this.portalAt_1;
          var key_1 = id(this, this_12.x_1, this_12.y_1);
          this_13.put_4fpzoq_k$(key_1, this_12);
          var o = portalWaiting.remove_gppy8k_k$(this_12.color_1);
          if (o == null) {
            // Inline function 'kotlin.collections.set' call
            var key_2 = this_12.color_1;
            portalWaiting.put_4fpzoq_k$(key_2, this_12);
          } else {
            this_12.other_1 = o;
            o.other_1 = this_12;
          }

          break;
        case 'sea':
          addSea(this, s);
          break;
        case 'lamp':
          this.lamps_1.add_utx5q5_k$(new Lamp(s.cx_aasb0d_k$(0), s.cy_9yoela_k$(1), indexOf_1('URDL', s.args_1.get_c1px32_k$(2)), this.lamps_1.get_size_woubt6_k$()));
          break;
        case 'room':
          this.rooms_1.add_utx5q5_k$(new Room(s.zone_1.name_1 + '/' + s.args_1.get_c1px32_k$(0), s.cx_aasb0d_k$(1), s.cy_9yoela_k$(2), s.cx_aasb0d_k$(3), s.cy_9yoela_k$(4), s.cx_aasb0d_k$(5), s.cy_9yoela_k$(6), indexOf_1('URDL', s.args_1.get_c1px32_k$(7)), s.cx_aasb0d_k$(8), s.cy_9yoela_k$(9), this.rooms_1.get_size_woubt6_k$()));
          break;
        case 'view':
          var tmp_16 = toDouble(s.args_1.get_c1px32_k$(0)) + s.zone_1.x0__1 - 0.5;
          var tmp_17 = toDouble(s.args_1.get_c1px32_k$(1)) - 0.5;
          // Inline function 'kotlin.collections.map' call

          var this_14 = step(until(2, s.args_1.get_size_woubt6_k$()), 4);
          // Inline function 'kotlin.collections.mapTo' call

          var destination_1 = ArrayList_init_$Create$_0(collectionSizeOrDefault(this_14, 10));
          var tmp0_iterator_1 = this_14.iterator_jk1svi_k$();
          while (tmp0_iterator_1.hasNext_bitz1p_k$()) {
            var item = tmp0_iterator_1.next_20eer_k$();
            // Inline function 'com.davidsnake.game.journey.JourneyGame.<anonymous>' call
            // Inline function 'kotlin.intArrayOf' call
            var tmp$ret$25 = new Int32Array([s.cx_aasb0d_k$(item), s.cy_9yoela_k$(item + 1 | 0), s.cx_aasb0d_k$(item + 2 | 0), s.cy_9yoela_k$(item + 3 | 0)]);
            destination_1.add_utx5q5_k$(tmp$ret$25);
          }

          this.views_1.add_utx5q5_k$(new View(tmp_16, tmp_17, destination_1));
          break;
        case 'sling':
          this.slings_1.add_utx5q5_k$(new Sling(s.cx_aasb0d_k$(0), s.cy_9yoela_k$(1)));
          break;
        case 'twin':
          var tmp_18 = s.cx_aasb0d_k$(0);
          var tmp_19 = s.cy_9yoela_k$(1);
          var tmp_20 = indexOf_1('URDL', s.args_1.get_c1px32_k$(2));
          var tmp_21 = s.has_5057c0_k$('mirror');
          var tmp5_elvis_lhs = s.opts_1.get_wei43m_k$('skin');
          this.twins_1.add_utx5q5_k$(new Twin(tmp_18, tmp_19, tmp_20, tmp_21, tmp5_elvis_lhs == null ? 'jonathan' : tmp5_elvis_lhs, numberToInt(s.num_9cuaqa_k$('shield', -1.0))));
          break;
        case 'sun':
          this.suns_1.add_utx5q5_k$(new Sun(s.cx_aasb0d_k$(0), s.cy_9yoela_k$(1), numberToInt(s.num_9cuaqa_k$('hold', 5.0) * 200), s.toX_mvo0vv_k$(0), s.toY_n7rxay_k$(1)));
          break;
        case 'laps':
          // Inline function 'kotlin.also' call

          var tmp_22 = s.cx_aasb0d_k$(1);
          var tmp_23 = s.cy_9yoela_k$(2);
          var tmp_24 = s.cx_aasb0d_k$(3);
          var tmp_25 = s.cy_9yoela_k$(4);
          var tmp_26 = channel(this, s);
          var tmp_27 = numberToInt(s.num_9cuaqa_k$('n', 7.0));
          var tmp6_safe_receiver = s.opts_1.get_wei43m_k$('line');
          var tmp_28;
          if (tmp6_safe_receiver == null) {
            tmp_28 = null;
          } else {
            // Inline function 'kotlin.let' call
            // Inline function 'kotlin.contracts.contract' call
            // Inline function 'com.davidsnake.game.journey.JourneyGame.<anonymous>' call
            tmp_28 = toInt(substringBefore(tmp6_safe_receiver, _Char___init__impl__6a9atx(44))) + s.zone_1.x0__1 | 0;
          }

          var tmp7_elvis_lhs = tmp_28;
          var tmp_29 = tmp7_elvis_lhs == null ? -1 : tmp7_elvis_lhs;
          var tmp8_safe_receiver = s.opts_1.get_wei43m_k$('line');
          var tmp_30;
          if (tmp8_safe_receiver == null) {
            tmp_30 = null;
          } else {
            // Inline function 'kotlin.let' call
            // Inline function 'kotlin.contracts.contract' call
            // Inline function 'com.davidsnake.game.journey.JourneyGame.<anonymous>' call
            tmp_30 = toInt(substringAfter(tmp8_safe_receiver, _Char___init__impl__6a9atx(44))) < s.cy_9yoela_k$(2);
          }

          var tmp9_elvis_lhs = tmp_30;
          var this_15 = new Laps(tmp_22, tmp_23, tmp_24, tmp_25, tmp_26, tmp_27, tmp_29, tmp9_elvis_lhs == null ? true : tmp9_elvis_lhs);
          // Inline function 'kotlin.contracts.contract' call

          // Inline function 'com.davidsnake.game.journey.JourneyGame.<anonymous>' call

          this.laps_1.add_utx5q5_k$(this_15);
          this_15.ch_1.sources_1.add_utx5q5_k$(this_15);
          break;
        case 'crown':
          this.crownX_1 = s.cx_aasb0d_k$(0);
          this.crownY_1 = s.cy_9yoela_k$(1);
          var tmp_31 = this;
          var tmp10_safe_receiver = s.opts_1.get_wei43m_k$('seat');
          var tmp11_safe_receiver = tmp10_safe_receiver == null ? null : split(tmp10_safe_receiver, charArrayOf([_Char___init__impl__6a9atx(44)]));
          var tmp_32;
          if (tmp11_safe_receiver == null) {
            tmp_32 = null;
          } else {
            // Inline function 'kotlin.let' call
            // Inline function 'kotlin.contracts.contract' call
            // Inline function 'com.davidsnake.game.journey.JourneyGame.<anonymous>' call
            tmp_32 = new Pair(toDouble(tmp11_safe_receiver.get_c1px32_k$(0)) + s.zone_1.x0__1, toDouble(tmp11_safe_receiver.get_c1px32_k$(1)));
          }

          tmp_31.seat_1 = tmp_32;
          break;
        case 'attack':
          this.attacks_1.add_utx5q5_k$(new Attack(s.cx_aasb0d_k$(0), s.cy_9yoela_k$(1), s.cx_aasb0d_k$(2), s.cy_9yoela_k$(3), s.num_9cuaqa_k$('rate', 1.0), s.num_9cuaqa_k$('along', -1.0)));
          break;
        case 'dark':
          this.darks_1.add_utx5q5_k$(new Region(s.cx_aasb0d_k$(0), s.cy_9yoela_k$(1), s.cx_aasb0d_k$(2), s.cy_9yoela_k$(3)));
          break;
        case 'gaps':
          this.gaps_1.add_utx5q5_k$(new Region(s.cx_aasb0d_k$(1), s.cy_9yoela_k$(2), s.cx_aasb0d_k$(3), s.cy_9yoela_k$(4), s.args_1.get_c1px32_k$(0)));
          break;
        default:
          break;
      }
    }
    // Inline function 'kotlin.require' call
    // Inline function 'kotlin.contracts.contract' call
    if (!portalWaiting.isEmpty_y1axqb_k$()) {
      // Inline function 'com.davidsnake.game.journey.JourneyGame.<anonymous>' call
      var message = 'a portal without its twin: ' + portalWaiting.get_keys_wop4xp_k$();
      throw IllegalArgumentException_init_$Create$_0(toString_1(message));
    }
    // Inline function 'kotlin.collections.map' call
    // Inline function 'kotlin.collections.filter' call
    // Inline function 'kotlin.collections.filterTo' call
    var this_16 = this.map_1.specs_1;
    var destination_2 = ArrayList_init_$Create$();
    var tmp0_iterator_2 = this_16.iterator_jk1svi_k$();
    while (tmp0_iterator_2.hasNext_bitz1p_k$()) {
      var element_1 = tmp0_iterator_2.next_20eer_k$();
      // Inline function 'com.davidsnake.game.journey.JourneyGame.<anonymous>' call
      if (element_1.kind_1 === 'gate' ? element_1.has_5057c0_k$('any') : false) {
        destination_2.add_utx5q5_k$(element_1);
      }
    }
    // Inline function 'kotlin.collections.mapTo' call
    var destination_3 = ArrayList_init_$Create$_0(collectionSizeOrDefault(destination_2, 10));
    var tmp0_iterator_3 = destination_2.iterator_jk1svi_k$();
    while (tmp0_iterator_3.hasNext_bitz1p_k$()) {
      var item_0 = tmp0_iterator_3.next_20eer_k$();
      // Inline function 'com.davidsnake.game.journey.JourneyGame.<anonymous>' call
      var tmp$ret$39 = item_0.zone_1.name_1 + '/' + item_0.args_1.get_c1px32_k$(0);
      destination_3.add_utx5q5_k$(tmp$ret$39);
    }
    var any = destination_3;
    // Inline function 'kotlin.collections.iterator' call
    var tmp12_iterator = this.channels_1.get_entries_p20ztl_k$().iterator_jk1svi_k$();
    $l$loop: while (tmp12_iterator.hasNext_bitz1p_k$()) {
      var tmp13_loop_parameter = tmp12_iterator.next_20eer_k$();
      // Inline function 'kotlin.collections.component1' call
      var name = tmp13_loop_parameter.get_key_18j28a_k$();
      // Inline function 'kotlin.collections.component2' call
      var c_1 = tmp13_loop_parameter.get_value_j01efc_k$();
      var parts = split(substringAfter(name, _Char___init__impl__6a9atx(47)), charArrayOf([_Char___init__impl__6a9atx(43)]));
      if (parts.get_size_woubt6_k$() === 1 ? !any.contains_aljjnj_k$(name) : false)
        continue $l$loop;
      var gems = ArrayList_init_$Create$();
      var tmp14_iterator = parts.iterator_jk1svi_k$();
      $l$loop_0: while (tmp14_iterator.hasNext_bitz1p_k$()) {
        var part = tmp14_iterator.next_20eer_k$();
        var tmp15_elvis_lhs = this.channels_1.get_wei43m_k$(substringBefore(name, _Char___init__impl__6a9atx(47)) + '/' + part);
        var tmp_33;
        if (tmp15_elvis_lhs == null) {
          continue $l$loop_0;
        } else {
          tmp_33 = tmp15_elvis_lhs;
        }
        var p = tmp_33;
        if (!(p === c_1)) {
          c_1.sources_1.addAll_h3ej1q_k$(p.sources_1);
        }
        if (any.contains_aljjnj_k$(name)) {
          gems.add_utx5q5_k$(new Gem(p.color_1, toList_0(p.sources_1)));
        } else {
          var tmp16_iterator = p.sources_1.iterator_jk1svi_k$();
          while (tmp16_iterator.hasNext_bitz1p_k$()) {
            var s_0 = tmp16_iterator.next_20eer_k$();
            gems.add_utx5q5_k$(new Gem(p.color_1, listOf(s_0)));
          }
        }
      }
      c_1.groups_1 = gems;
    }
    if (this.crownX_1 < 0) {
      var tmp$ret$48;
      $l$block_2: {
        // Inline function 'kotlin.collections.maxByOrNull' call
        // Inline function 'kotlin.collections.filter' call
        // Inline function 'kotlin.collections.filterTo' call
        var this_17 = get_indices(this.map_1.tile_1);
        var destination_4 = ArrayList_init_$Create$();
        var tmp0_iterator_4 = this_17.iterator_jk1svi_k$();
        while (tmp0_iterator_4.hasNext_bitz1p_k$()) {
          var element_2 = tmp0_iterator_4.next_20eer_k$();
          // Inline function 'com.davidsnake.game.journey.JourneyGame.<anonymous>' call
          if (this.map_1.tile_1[element_2] === get_FLOOR()) {
            destination_4.add_utx5q5_k$(element_2);
          }
        }
        var iterator_0 = destination_4.iterator_jk1svi_k$();
        if (!iterator_0.hasNext_bitz1p_k$()) {
          tmp$ret$48 = null;
          break $l$block_2;
        }
        var maxElem = iterator_0.next_20eer_k$();
        if (!iterator_0.hasNext_bitz1p_k$()) {
          tmp$ret$48 = maxElem;
          break $l$block_2;
        }
        // Inline function 'com.davidsnake.game.journey.JourneyGame.<anonymous>' call
        var maxValue = maxElem % this.map_1.w_1 | 0;
        do {
          var e_0 = iterator_0.next_20eer_k$();
          // Inline function 'com.davidsnake.game.journey.JourneyGame.<anonymous>' call
          var v_0 = e_0 % this.map_1.w_1 | 0;
          if (compareTo(maxValue, v_0) < 0) {
            maxElem = e_0;
            maxValue = v_0;
          }
        }
         while (iterator_0.hasNext_bitz1p_k$());
        tmp$ret$48 = maxElem;
      }
      var end = ensureNotNull(tmp$ret$48);
      this.crownX_1 = end % this.map_1.w_1 | 0;
      this.crownY_1 = end / this.map_1.w_1 | 0;
    }
    var tmp17_iterator = this.twins_1.iterator_jk1svi_k$();
    while (tmp17_iterator.hasNext_bitz1p_k$()) {
      var t = tmp17_iterator.next_20eer_k$();
      var tmp_34 = t;
      var tmp$ret$52;
      $l$block_3: {
        // Inline function 'kotlin.collections.lastOrNull' call
        var this_18 = this.rooms_1;
        var iterator_1 = this_18.listIterator_70e65o_k$(this_18.get_size_woubt6_k$());
        while (iterator_1.hasPrevious_qh0629_k$()) {
          var element_3 = iterator_1.previous_l2dfd5_k$();
          // Inline function 'com.davidsnake.game.journey.JourneyGame.<anonymous>' call
          if (element_3.has_b7tqee_k$(t.x_1, t.y_1)) {
            tmp$ret$52 = element_3;
            break $l$block_3;
          }
        }
        tmp$ret$52 = null;
      }
      tmp_34.room_1 = tmp$ret$52;
    }
    this.toGoal_1 = slope(this);
    this.camera_1 = new Camera(this);
    this.trX_1 = new Int32Array(2048);
    this.trY_1 = new Int32Array(2048);
    this.trS_1 = new Int32Array(2048);
    this.last_1 = 0;
    this.base_1 = 0;
    this.root_1 = 0;
    this.prog_1 = 0;
    this.dir_1 = get_UP();
    this.turnedAt_1 = -1;
    this.notes_1 = 0;
    this.score_1 = 0;
    this.bankedAt_1 = -9999;
    this.harpsTaken_1 = 0;
    this.falls_1 = 0;
    this.hits_1 = 0;
    this.playTicks_1 = 0;
    this.safeUntil_1 = 0;
    this.fellAt_1 = -1;
    this.wonAt_1 = -1;
    this.overAt_1 = -1;
    this.grewAt_1 = -9999;
    this.still_1 = 0;
    this.bumps_1 = 0;
    this.headX_1 = 0.0;
    this.headY_1 = 0.0;
    this.headAng_1 = 0.0;
    this.bodyS_1 = 0.0;
    this.offX_1 = 0.0;
    this.offY_1 = 0.0;
    this.prevHeadX_1 = 0.0;
    this.prevHeadY_1 = 0.0;
    this.prevHeadAng_1 = 0.0;
    this.prevBodyS_1 = 0.0;
    this.want_1 = ArrayList_init_$Create$();
    this.wantUntil_1 = 0;
    this.fold_1 = -1;
    this.knot_1 = -1;
    this.knotAt_1 = -9999;
    this.looking_1 = false;
    this.lookFor_1 = 0;
    this.room_1 = null;
    this.emergeAt_1 = 0;
    this.ashore_1 = null;
    this.riseNotes_1 = 0;
    this.lost_1 = false;
    this.upAt_1 = -1;
    this.lastBefore_1 = 0;
    this.sunUntil_1 = 0;
    this.nextHarpAt_1 = 0;
    this.revealAt_1 = -1;
    this.sauls_1 = ArrayList_init_$Create$();
    this.spears_1 = ArrayList_init_$Create$();
    this.stuckSpears_1 = ArrayList_init_$Create$();
    this.attackWait_1 = 400;
    this.attackNow_1 = null;
    this.ahead_1 = new Int32Array(3);
    this.far_1 = 0.0;
    var tmp_35 = this;
    // Inline function 'kotlin.also' call
    var this_19 = booleanArray(imul(this.map_1.w_1, this.map_1.h_1));
    // Inline function 'kotlin.contracts.contract' call
    // Inline function 'com.davidsnake.game.journey.JourneyGame.outside.<anonymous>' call
    var q = ArrayDeque_init_$Create$();
    var inductionVariable_5 = 0;
    var last_5 = this.map_1.w_1;
    if (inductionVariable_5 < last_5)
      do {
        var x_2 = inductionVariable_5;
        inductionVariable_5 = inductionVariable_5 + 1 | 0;
        outside$_anonymous_$see_9au319(this, this_19, q, x_2, 0);
        outside$_anonymous_$see_9au319(this, this_19, q, x_2, this.map_1.h_1 - 1 | 0);
      }
       while (inductionVariable_5 < last_5);
    var inductionVariable_6 = 0;
    var last_6 = this.map_1.h_1;
    if (inductionVariable_6 < last_6)
      do {
        var y_2 = inductionVariable_6;
        inductionVariable_6 = inductionVariable_6 + 1 | 0;
        outside$_anonymous_$see_9au319(this, this_19, q, 0, y_2);
        outside$_anonymous_$see_9au319(this, this_19, q, this.map_1.w_1 - 1 | 0, y_2);
      }
       while (inductionVariable_6 < last_6);
    $l$loop_1: while (true) {
      // Inline function 'kotlin.collections.isNotEmpty' call
      if (!!q.isEmpty_y1axqb_k$()) {
        break $l$loop_1;
      }
      var c_2 = q.removeFirst_58pi0k_k$();
      var inductionVariable_7 = 0;
      if (inductionVariable_7 <= 3)
        do {
          var k = inductionVariable_7;
          inductionVariable_7 = inductionVariable_7 + 1 | 0;
          outside$_anonymous_$see_9au319(this, this_19, q, (c_2 % this.map_1.w_1 | 0) + dx(k) | 0, (c_2 / this.map_1.w_1 | 0) + dy(k) | 0);
        }
         while (inductionVariable_7 <= 3);
    }
    tmp_35.outside_1 = this_19;
  }
  protoOf(JourneyGame).set_6wwil8_k$ = function (s) {
    this.how_1 = s;
    var tmp0_iterator = this.seas_1.iterator_jk1svi_k$();
    while (tmp0_iterator.hasNext_bitz1p_k$()) {
      var a = tmp0_iterator.next_20eer_k$();
      var tmp = a;
      // Inline function 'kotlin.math.max' call
      var b = numberToInt(a.holdTicks_1 * this.how_1.get_6bo4tg_k$('clock') / 100);
      tmp.hold_1 = Math.max(1, b);
    }
  };
  protoOf(JourneyGame).get_timed_iz2xhq_k$ = function () {
    return plus(this.buttons_1, this.targets_1);
  };
  protoOf(JourneyGame).channelOf_zdliwx_k$ = function (z, name) {
    var tmp;
    if (name === 'crown') {
      tmp = this.crowned_1;
    } else if (name === 'sun') {
      tmp = this.sunny_1;
    } else if (charSequenceGet(name, 0) === _Char___init__impl__6a9atx(64)) {
      // Inline function 'kotlin.let' call
      // Inline function 'kotlin.contracts.contract' call
      // Inline function 'com.davidsnake.game.journey.JourneyGame.channelOf.<anonymous>' call
      var name_for_destructuring_parameter_0_fjsvno = split(drop_0(name, 1), charArrayOf([_Char___init__impl__6a9atx(44)]));
      // Inline function 'kotlin.collections.component1' call
      var x = name_for_destructuring_parameter_0_fjsvno.get_c1px32_k$(0);
      // Inline function 'kotlin.collections.component2' call
      var y = name_for_destructuring_parameter_0_fjsvno.get_c1px32_k$(1);
      // Inline function 'kotlin.also' call
      var this_0 = new Channel(name);
      // Inline function 'kotlin.contracts.contract' call
      // Inline function 'com.davidsnake.game.journey.JourneyGame.channelOf.<anonymous>.<anonymous>' call
      var tmp$ret$3;
      $l$block: {
        // Inline function 'kotlin.collections.first' call
        var tmp0_iterator = plus(plus(this.buttons_1, this.plates_1), this.targets_1).iterator_jk1svi_k$();
        while (tmp0_iterator.hasNext_bitz1p_k$()) {
          var element = tmp0_iterator.next_20eer_k$();
          // Inline function 'com.davidsnake.game.journey.JourneyGame.channelOf.<anonymous>.<anonymous>.<anonymous>' call
          if (element.has_b7tqee_k$(toInt(x) + z.x0__1 | 0, toInt(y))) {
            tmp$ret$3 = element;
            break $l$block;
          }
        }
        throw NoSuchElementException_init_$Create$_0('Collection contains no element matching the predicate.');
      }
      var tmp_0 = tmp$ret$3;
      this_0.sources_1.add_utx5q5_k$(isInterface(tmp_0, Source) ? tmp_0 : THROW_CCE());
      tmp = this_0;
    } else {
      tmp = ensureNotNull(this.channels_1.get_wei43m_k$(z.name_1 + '/' + name));
    }
    return tmp;
  };
  protoOf(JourneyGame).isPath_ypu627_k$ = function (x, y) {
    var tmp;
    if (this.map_1.at_iibvv1_k$(x, y) === get_FLOOR()) {
      tmp = true;
    } else {
      var tmp_0;
      if (this.map_1.at_iibvv1_k$(x, y) === get_GAP()) {
        // Inline function 'kotlin.collections.contains' call
        var this_0 = this.bridgeAt_1;
        // Inline function 'kotlin.collections.containsKey' call
        var key = id(this, x, y);
        tmp_0 = (isInterface(this_0, Map_0) ? this_0 : THROW_CCE()).containsKey_aw81wo_k$(key);
      } else {
        tmp_0 = false;
      }
      tmp = tmp_0;
    }
    return tmp;
  };
  protoOf(JourneyGame).seaOn_j16cr2_k$ = function (x, y) {
    return this.seaAt_1.get_wei43m_k$(id(this, x, y));
  };
  protoOf(JourneyGame).goalAt_ichqze_k$ = function (x, y) {
    return this.map_1.inside_c6756s_k$(x, y) ? this.toGoal_1[id(this, x, y)] : -1;
  };
  protoOf(JourneyGame).open_68186_k$ = function (x, y) {
    if (!this.map_1.inside_c6756s_k$(x, y))
      return false;
    var i = id(this, x, y);
    var tmp0_subject = this.map_1.tile_1[i];
    var tmp;
    if (tmp0_subject === get_FLOOR()) {
      var tmp_0;
      var tmp1_safe_receiver = this.gateAt_1.get_wei43m_k$(i);
      var tmp2_elvis_lhs = tmp1_safe_receiver == null ? null : tmp1_safe_receiver.get_passable_bortxo_k$();
      if (tmp2_elvis_lhs == null ? true : tmp2_elvis_lhs) {
        var tmp3_safe_receiver = this.seaAt_1.get_wei43m_k$(i);
        var tmp4_elvis_lhs = tmp3_safe_receiver == null ? null : tmp3_safe_receiver.dry_7vgxn1_k$(i);
        tmp_0 = tmp4_elvis_lhs == null ? true : tmp4_elvis_lhs;
      } else {
        tmp_0 = false;
      }
      tmp = tmp_0;
    } else if (tmp0_subject === get_GAP()) {
      var tmp5_safe_receiver = this.bridgeAt_1.get_wei43m_k$(i);
      var tmp6_elvis_lhs = tmp5_safe_receiver == null ? null : tmp5_safe_receiver.passable_upfezv_k$(x, y);
      tmp = tmp6_elvis_lhs == null ? false : tmp6_elvis_lhs;
    } else {
      tmp = false;
    }
    return tmp;
  };
  protoOf(JourneyGame).get_ox_kntnri_k$ = function () {
    return this.trX_1[this.last_1 & 2047];
  };
  protoOf(JourneyGame).get_oy_kntnrh_k$ = function () {
    return this.trY_1[this.last_1 & 2047];
  };
  protoOf(JourneyGame).get_safe_wou5ee_k$ = function () {
    return this.now_1 < this.safeUntil_1;
  };
  protoOf(JourneyGame).get_sinceBorder_z0j89p_k$ = function () {
    return this.base_1 === this.last_1 ? this.prog_1 + 18 | 0 : this.prog_1 - 18 | 0;
  };
  protoOf(JourneyGame).get_intendedDir_cviupz_k$ = function () {
    var tmp;
    // Inline function 'kotlin.collections.isNotEmpty' call
    if (!this.want_1.isEmpty_y1axqb_k$()) {
      tmp = last(this.want_1);
    } else {
      tmp = this.dir_1;
    }
    return tmp;
  };
  protoOf(JourneyGame).get_hasTail_cshnoh_k$ = function () {
    return this.notes_1 > 0;
  };
  protoOf(JourneyGame).room_7u410d_k$ = function (d) {
    var n = 0;
    var x = this.get_ox_kntnri_k$();
    var y = this.get_oy_kntnrh_k$();
    $l$loop: while (n < 6) {
      x = x + dx(d) | 0;
      y = y + dy(d) | 0;
      if (!this.open_68186_k$(x, y) ? true : this.noteOn_6e3o7j_k$(x, y) >= 0)
        break $l$loop;
      n = n + 1 | 0;
    }
    return n;
  };
  protoOf(JourneyGame).noteOn_6e3o7j_k$ = function (x, y) {
    var s0 = this.trS_1[this.last_1 & 2047];
    var i = this.last_1 - 1 | 0;
    while (i >= this.root_1) {
      var k = i & 2047;
      var n = (s0 - this.trS_1[k] | 0) - 1 | 0;
      if (n >= this.notes_1)
        return -1;
      if ((n >= 0 ? this.trX_1[k] === x : false) ? this.trY_1[k] === y : false)
        return n;
      i = i - 1 | 0;
    }
    return -1;
  };
  protoOf(JourneyGame).wayPoint_khzyg2_k$ = function (s, out) {
    // Inline function 'kotlin.math.min' call
    var a = this.last_1;
    var b = this.base_1 + 1 | 0;
    var i = Math.min(a, b);
    while (i > this.root_1 ? this.trS_1[i & 2047] > s : false) {
      i = i - 1 | 0;
    }
    while ((i + 1 | 0) <= this.last_1 ? this.trS_1[(i + 1 | 0) & 2047] <= s : false) {
      i = i + 1 | 0;
    }
    var k = i & 2047;
    var f = s - this.trS_1[k];
    if (f < 0.0) {
      out[0] = this.trX_1[k];
      out[1] = this.trY_1[k];
      out[2] = 0.0;
      return Unit_instance;
    }
    var x;
    var y;
    if (i < this.last_1) {
      var j = (i + 1 | 0) & 2047;
      x = this.trX_1[k] + (this.trX_1[j] - this.trX_1[k] | 0) * f;
      y = this.trY_1[k] + (this.trY_1[j] - this.trY_1[k] | 0) * f;
    } else {
      x = this.trX_1[k] + dx(this.dir_1) * f;
      y = this.trY_1[k] + dy(this.dir_1) * f;
    }
    out[0] = x;
    out[1] = y;
    out[2] = this.portals_1.isEmpty_y1axqb_k$() ? 1.0 : this.portalSize_7v8jyl_k$(x, y);
  };
  protoOf(JourneyGame).portalSize_7v8jyl_k$ = function (x, y) {
    var tmp0_iterator = this.portals_1.iterator_jk1svi_k$();
    while (tmp0_iterator.hasNext_bitz1p_k$()) {
      var p = tmp0_iterator.next_20eer_k$();
      // Inline function 'kotlin.math.abs' call
      var x_0 = x - p.x_1;
      var tmp = Math.abs(x_0);
      // Inline function 'kotlin.math.abs' call
      var x_1 = y - p.y_1;
      var d = tmp + Math.abs(x_1);
      if (d < 1.0) {
        // Inline function 'kotlin.math.max' call
        return Math.max(0.3, d);
      }
    }
    return 1.0;
  };
  protoOf(JourneyGame).turn_q7x579_k$ = function (d) {
    if (this.state_1.equals(State_WAIT_getInstance())) {
      this.state_1 = State_PLAY_getInstance();
      if (this.upAt_1 >= 0)
        this.safeUntil_1 = this.now_1 + 260 | 0;
    }
    if (!this.state_1.equals(State_PLAY_getInstance()))
      return Unit_instance;
    if (this.looking_1) {
      if (this.get_deaf_woknfz_k$())
        return Unit_instance;
      this.looking_1 = false;
    }
    if (d === this.get_intendedDir_cviupz_k$()) {
      if (this.want_1.get_size_woubt6_k$() === 1)
        this.wantUntil_1 = this.now_1 + 60 | 0;
      return Unit_instance;
    }
    if (this.want_1.get_size_woubt6_k$() === 2) {
      this.want_1.removeAt_6niowx_k$(1);
    }
    if (this.want_1.get_size_woubt6_k$() === 1 ? this.want_1.get_c1px32_k$(0) === ((d + 2 | 0) % 4 | 0) ? true : this.want_1.get_c1px32_k$(0) === ((this.dir_1 + 2 | 0) % 4 | 0) : false) {
      this.want_1.clear_j9egeb_k$();
    }
    if (this.want_1.isEmpty_y1axqb_k$() ? true : this.want_1.get_c1px32_k$(0) === d)
      this.wantUntil_1 = this.now_1 + 60 | 0;
    if (this.want_1.isEmpty_y1axqb_k$() ? true : !(this.want_1.get_c1px32_k$(0) === d)) {
      this.want_1.add_utx5q5_k$(d);
    }
    if (this.now_1 < this.emergeAt_1) {
      var tmp = this;
      // Inline function 'kotlin.math.max' call
      var a = this.wantUntil_1;
      var b = this.emergeAt_1 + 60 | 0;
      tmp.wantUntil_1 = Math.max(a, b);
      return Unit_instance;
    }
    steer(this);
    if ((firstOrNull(this.want_1) === d ? !(d === ((this.dir_1 + 2 | 0) % 4 | 0)) : false) ? canEnter(this, this.get_ox_kntnri_k$() + dx(d) | 0, this.get_oy_kntnrh_k$() + dy(d) | 0, d) : false) {
      knotted(this, this.get_ox_kntnri_k$() + dx(d) | 0, this.get_oy_kntnrh_k$() + dy(d) | 0);
    }
  };
  protoOf(JourneyGame).get_deaf_woknfz_k$ = function () {
    return this.looking_1 ? this.lookFor_1 < 90 : false;
  };
  protoOf(JourneyGame).holdOf_312es9_k$ = function (b) {
    return numberToInt(b.get_hold_wonf2g_k$() * this.how_1.get_6bo4tg_k$('clock') / 100);
  };
  protoOf(JourneyGame).left_wgzu6u_k$ = function (b) {
    var tmp;
    if (!b.get_runs_wotxg1_k$()) {
      tmp = 1.0;
    } else {
      // Inline function 'kotlin.math.max' call
      var b_0 = 1 - (this.now_1 - b.get_onAt_woru7v_k$() | 0) / this.holdOf_312es9_k$(b);
      tmp = Math.max(0.0, b_0);
    }
    return tmp;
  };
  protoOf(JourneyGame).nameOf_tm9s3b_k$ = function (l) {
    // Inline function 'kotlin.let' call
    // Inline function 'kotlin.contracts.contract' call
    // Inline function 'com.davidsnake.game.journey.JourneyGame.nameOf.<anonymous>' call
    var z = this.map_1.zoneAt_6l0jg9_k$(l.x_1);
    // Inline function 'kotlin.collections.filter' call
    // Inline function 'kotlin.collections.filterTo' call
    var this_0 = this.lamps_1;
    var destination = ArrayList_init_$Create$();
    var tmp0_iterator = this_0.iterator_jk1svi_k$();
    while (tmp0_iterator.hasNext_bitz1p_k$()) {
      var element = tmp0_iterator.next_20eer_k$();
      // Inline function 'com.davidsnake.game.journey.JourneyGame.nameOf.<anonymous>.<anonymous>' call
      var containsLower = z.x0__1;
      var containsUpper = z.x0__1 + z.w_1 | 0;
      var containsArg = element.x_1;
      if (containsLower <= containsArg ? containsArg < containsUpper : false) {
        destination.add_utx5q5_k$(element);
      }
    }
    return z.name_1 + ':' + destination.indexOf_si1fv9_k$(l);
  };
  protoOf(JourneyGame).lampNamed_fz4ntl_k$ = function (name) {
    var tmp0_safe_receiver = toIntOrNull(name);
    if (tmp0_safe_receiver == null)
      null;
    else {
      // Inline function 'kotlin.let' call
      // Inline function 'kotlin.contracts.contract' call
      return !(0 <= tmp0_safe_receiver ? tmp0_safe_receiver <= 23 : false) ? -1 : this.lampNamed_fz4ntl_k$(tmp0_safe_receiver < 4 ? 'palace' : tmp0_safe_receiver < 10 ? 'gardens' : tmp0_safe_receiver < 17 ? 'desert' : 'sea');
    }
    var tmp$ret$2;
    $l$block: {
      // Inline function 'kotlin.collections.firstOrNull' call
      var tmp0_iterator = this.map_1.zones_1.iterator_jk1svi_k$();
      while (tmp0_iterator.hasNext_bitz1p_k$()) {
        var element = tmp0_iterator.next_20eer_k$();
        // Inline function 'com.davidsnake.game.journey.JourneyGame.lampNamed.<anonymous>' call
        if (element.name_1 === substringBefore(name, _Char___init__impl__6a9atx(58))) {
          tmp$ret$2 = element;
          break $l$block;
        }
      }
      tmp$ret$2 = null;
    }
    var tmp1_elvis_lhs = tmp$ret$2;
    var tmp;
    if (tmp1_elvis_lhs == null) {
      return -1;
    } else {
      tmp = tmp1_elvis_lhs;
    }
    var z = tmp;
    // Inline function 'kotlin.collections.filter' call
    // Inline function 'kotlin.collections.filterTo' call
    var this_0 = this.lamps_1;
    var destination = ArrayList_init_$Create$();
    var tmp0_iterator_0 = this_0.iterator_jk1svi_k$();
    while (tmp0_iterator_0.hasNext_bitz1p_k$()) {
      var element_0 = tmp0_iterator_0.next_20eer_k$();
      // Inline function 'com.davidsnake.game.journey.JourneyGame.lampNamed.<anonymous>' call
      var containsLower = z.x0__1;
      var containsUpper = z.x0__1 + z.w_1 | 0;
      var containsArg = element_0.x_1;
      if (containsLower <= containsArg ? containsArg < containsUpper : false) {
        destination.add_utx5q5_k$(element_0);
      }
    }
    var there = destination;
    var tmp2_elvis_lhs = toIntOrNull(substringAfter(name, _Char___init__impl__6a9atx(58), '0'));
    var tmp3_elvis_lhs = getOrNull(there, tmp2_elvis_lhs == null ? 0 : tmp2_elvis_lhs);
    var tmp4_safe_receiver = tmp3_elvis_lhs == null ? firstOrNull(there) : tmp3_elvis_lhs;
    var tmp5_elvis_lhs = tmp4_safe_receiver == null ? null : tmp4_safe_receiver.order_1;
    return tmp5_elvis_lhs == null ? -1 : tmp5_elvis_lhs;
  };
  protoOf(JourneyGame).get_lamp_wopoo1_k$ = function () {
    var tmp$ret$1;
    $l$block: {
      // Inline function 'kotlin.collections.lastOrNull' call
      var this_0 = this.lamps_1;
      var iterator = this_0.listIterator_70e65o_k$(this_0.get_size_woubt6_k$());
      while (iterator.hasPrevious_qh0629_k$()) {
        var element = iterator.previous_l2dfd5_k$();
        // Inline function 'com.davidsnake.game.journey.JourneyGame.<get-lamp>.<anonymous>' call
        if (element.lit_1) {
          tmp$ret$1 = element;
          break $l$block;
        }
      }
      tmp$ret$1 = null;
    }
    return tmp$ret$1;
  };
  protoOf(JourneyGame).get_washed_l9gt53_k$ = function () {
    return !(this.ashore_1 == null);
  };
  protoOf(JourneyGame).get_stopped_twbk0s_k$ = function () {
    return this.now_1 < this.sunUntil_1;
  };
  protoOf(JourneyGame).lane_34wpas_k$ = function (px, py, d) {
    var x = px;
    var y = py;
    var n = 0;
    while (this.isPath_ypu627_k$(x, y)) {
      x = x - dx(d) | 0;
      y = y - dy(d) | 0;
      var tmp;
      var tmp_0;
      n = n + 1 | 0;
      if (n > 26) {
        tmp_0 = true;
      } else {
        tmp_0 = !this.map_1.inside_c6756s_k$(x, y);
      }
      if (tmp_0) {
        tmp = true;
      } else {
        tmp = !flies(this, x, y) ? !(this.gateAt_1.get_wei43m_k$(id(this, x, y)) == null) : false;
      }
      if (tmp)
        return null;
    }
    return this.laneFrom$default_o40ogx_k$(x, y, d);
  };
  protoOf(JourneyGame).laneFrom_hwcxvn_k$ = function (sx, sy, d, far) {
    var len = 0;
    var x = sx;
    var y = sy;
    var away = 0;
    var seen = false;
    while (len < 60) {
      var nx = x + dx(d) | 0;
      var ny = y + dy(d) | 0;
      var t = this.targetAt_1.get_wei43m_k$(id(this, nx, ny));
      if ((!(t == null) ? t.get_rings_ixzd3u_k$() : false) ? !t.rope_1 ? true : this.map_1.at_iibvv1_k$(nx, ny) === get_SOLID() : false)
        return new Lane(sx, sy, d, len + 1 | 0, false, t, len + 1 | 0);
      if (!flies(this, nx, ny))
        return new Lane(sx, sy, d, len, false, ropeOn(this, sx, sy, d, len), ropeAt(this, sx, sy, d, len));
      x = nx;
      y = ny;
      len = len + 1 | 0;
      if (this.isPath_ypu627_k$(x, y)) {
        away = 0;
        seen = true;
      } else {
        var tmp;
        var tmp_0;
        if (seen) {
          away = away + 1 | 0;
          tmp_0 = away >= 4;
        } else {
          tmp_0 = false;
        }
        if (tmp_0) {
          var tmp_1;
          if (far) {
            var tmp$ret$5;
            $l$block_0: {
              // Inline function 'kotlin.collections.any' call
              // Inline function 'kotlin.collections.takeWhile' call
              // Inline function 'kotlin.collections.map' call
              var this_0 = numberRangeToNumber(1, 16);
              // Inline function 'kotlin.collections.mapTo' call
              var destination = ArrayList_init_$Create$_0(collectionSizeOrDefault(this_0, 10));
              var tmp0_iterator = this_0.iterator_jk1svi_k$();
              while (tmp0_iterator.hasNext_bitz1p_k$()) {
                var item = tmp0_iterator.next_20eer_k$();
                // Inline function 'com.davidsnake.game.journey.JourneyGame.laneFrom.<anonymous>' call
                var tmp$ret$0 = new Pair(x + imul(dx(d), item) | 0, y + imul(dy(d), item) | 0);
                destination.add_utx5q5_k$(tmp$ret$0);
              }
              var list = ArrayList_init_$Create$();
              var tmp0_iterator_0 = destination.iterator_jk1svi_k$();
              $l$loop: while (tmp0_iterator_0.hasNext_bitz1p_k$()) {
                var item_0 = tmp0_iterator_0.next_20eer_k$();
                // Inline function 'com.davidsnake.game.journey.JourneyGame.laneFrom.<anonymous>' call
                if (!flies(this, item_0.first_1, item_0.second_1))
                  break $l$loop;
                list.add_utx5q5_k$(item_0);
              }
              var tmp_2;
              if (isInterface(list, Collection)) {
                tmp_2 = list.isEmpty_y1axqb_k$();
              } else {
                tmp_2 = false;
              }
              if (tmp_2) {
                tmp$ret$5 = false;
                break $l$block_0;
              }
              var tmp0_iterator_1 = list.iterator_jk1svi_k$();
              while (tmp0_iterator_1.hasNext_bitz1p_k$()) {
                var element = tmp0_iterator_1.next_20eer_k$();
                // Inline function 'com.davidsnake.game.journey.JourneyGame.laneFrom.<anonymous>' call
                if (this.isPath_ypu627_k$(element.first_1, element.second_1)) {
                  tmp$ret$5 = true;
                  break $l$block_0;
                }
              }
              tmp$ret$5 = false;
            }
            tmp_1 = tmp$ret$5;
          } else {
            tmp_1 = false;
          }
          tmp = !tmp_1;
        } else {
          tmp = false;
        }
        if (tmp) {
          return new Lane(sx, sy, d, len, true, ropeOn(this, sx, sy, d, len), ropeAt(this, sx, sy, d, len));
        }
      }
    }
    return new Lane(sx, sy, d, len, true, null, -1);
  };
  protoOf(JourneyGame).laneFrom$default_o40ogx_k$ = function (sx, sy, d, far, $super) {
    far = far === VOID ? false : far;
    return $super === VOID ? this.laneFrom_hwcxvn_k$(sx, sy, d, far) : $super.laneFrom_hwcxvn_k$.call(this, sx, sy, d, far);
  };
  protoOf(JourneyGame).pauseAt_b2oacd_k$ = function (f) {
    return 4.2 + -2.3000000000000003 * f;
  };
  protoOf(JourneyGame).pairAt_msffnr_k$ = function (f) {
    // Inline function 'kotlin.math.max' call
    var b = 0.9 * (f - 0.35);
    return Math.max(0.0, b);
  };
  protoOf(JourneyGame).onGap_1vhtvt_k$ = function (x, y) {
    var tmp$ret$1;
    $l$block: {
      // Inline function 'kotlin.collections.lastOrNull' call
      var this_0 = this.gaps_1;
      var iterator = this_0.listIterator_70e65o_k$(this_0.get_size_woubt6_k$());
      while (iterator.hasPrevious_qh0629_k$()) {
        var element = iterator.previous_l2dfd5_k$();
        // Inline function 'com.davidsnake.game.journey.JourneyGame.onGap.<anonymous>' call
        if (element.has_mybgva_k$(x, y)) {
          tmp$ret$1 = element;
          break $l$block;
        }
      }
      tmp$ret$1 = null;
    }
    var tmp0_safe_receiver = tmp$ret$1;
    var tmp1_elvis_lhs = tmp0_safe_receiver == null ? null : tmp0_safe_receiver.what_1;
    return tmp1_elvis_lhs == null ? this.map_1.zoneAt_6l0jg9_k$(numberToInt(x)).onGap_1 : tmp1_elvis_lhs;
  };
  protoOf(JourneyGame).begin_c7o8ip_k$ = function (at, withNotes, withScore, taken, rests) {
    this.score_1 = withScore;
    var tmp0_iterator = taken.iterator_jk1svi_k$();
    while (tmp0_iterator.hasNext_bitz1p_k$()) {
      var i = tmp0_iterator.next_20eer_k$();
      var tmp1_safe_receiver = getOrNull(this.harps_1, i);
      if (tmp1_safe_receiver != null)
        tmp1_safe_receiver.taken_1 = true;
    }
    this.harpsTaken_1 = taken.get_size_woubt6_k$();
    if (at < 0) {
      putDavid(this, this.startX_1, this.startY_1, this.startDir_1, withNotes >= 0 ? withNotes : !(this.harpRoom_1 == null) ? 0 : 5);
      if (this.harpRoom_1 == null)
        this.revealAt_1 = -100000;
      else
        this.attackWait_1 = 1600;
    } else {
      var past = getOrNull(this.rooms_1, at - 2000 | 0);
      if (!(past == null))
        return beginBehind(this, past, withNotes, rests);
      var r = getOrNull(this.rooms_1, at - 1000 | 0);
      var tmp$ret$1;
      $l$block: {
        // Inline function 'kotlin.collections.lastOrNull' call
        var this_0 = this.lamps_1;
        var iterator = this_0.listIterator_70e65o_k$(this_0.get_size_woubt6_k$());
        while (iterator.hasPrevious_qh0629_k$()) {
          var element = iterator.previous_l2dfd5_k$();
          // Inline function 'com.davidsnake.game.journey.JourneyGame.begin.<anonymous>' call
          if (!(r == null) ? this.goalAt_ichqze_k$(element.x_1, element.y_1) >= this.goalAt_ichqze_k$(r.px_1, r.py_1) : element.order_1 <= at) {
            tmp$ret$1 = element;
            break $l$block;
          }
        }
        tmp$ret$1 = null;
      }
      var l = tmp$ret$1;
      var tmp2_iterator = this.lamps_1.iterator_jk1svi_k$();
      while (tmp2_iterator.hasNext_bitz1p_k$()) {
        var o = tmp2_iterator.next_20eer_k$();
        if (!(l == null) ? o.order_1 <= l.order_1 : false) {
          o.lit_1 = true;
          o.litAt_1 = -9999;
        }
      }
      if (!(r == null)) {
        putDavid(this, r.px_1, r.py_1, r.dir_1, withNotes >= 0 ? withNotes : 5);
      } else {
        putDavid(this, ensureNotNull(l).x_1, l.y_1, l.dir_1, withNotes >= 0 ? withNotes : 5);
      }
      this.room_1 = r;
      if (r != null)
        r.seen_1 = true;
      opened(this);
      var tmp4_iterator = this.rooms_1.iterator_jk1svi_k$();
      while (tmp4_iterator.hasNext_bitz1p_k$()) {
        var q = tmp4_iterator.next_20eer_k$();
        if (this.goalAt_ichqze_k$(q.px_1, q.py_1) > this.goalAt_ichqze_k$(this.get_ox_kntnri_k$(), this.get_oy_kntnrh_k$()))
          q.seen_1 = true;
      }
      var look = !(r == null) ? this.how_1.yes_xw0oj7_k$('look') : false;
      this.state_1 = (rests ? !look : false) ? State_WAIT_getInstance() : State_PLAY_getInstance();
      if (rests ? look : false) {
        this.room_1 = null;
        ensureNotNull(r).seen_1 = false;
        enter(this, this.get_ox_kntnri_k$(), this.get_oy_kntnrh_k$());
      }
      var g0 = this.goalAt_ichqze_k$(this.startX_1, this.startY_1);
      if (g0 > 0) {
        var tmp = this;
        // Inline function 'kotlin.math.max' call
        var b = 1 - this.goalAt_ichqze_k$(this.get_ox_kntnri_k$(), this.get_oy_kntnrh_k$()) / g0;
        tmp.far_1 = Math.max(0.0, b);
      }
    }
    asTheyStand(this);
    this.camera_1.jump_yhukim_k$();
  };
  protoOf(JourneyGame).get_held_won7ni_k$ = function () {
    return (this.looking_1 ? true : this.camera_1.get_waits_j0l4s5_k$()) ? !this.state_1.equals(State_FALLEN_getInstance()) : false;
  };
  protoOf(JourneyGame).tick_pmio1f_k$ = function () {
    this.ticks_1 = this.ticks_1 + 1 | 0;
    if (this.get_held_won7ni_k$()) {
      this.prevHeadX_1 = this.headX_1;
      this.prevHeadY_1 = this.headY_1;
      this.prevHeadAng_1 = this.headAng_1;
      this.prevBodyS_1 = this.bodyS_1;
      if (this.looking_1) {
        this.lookFor_1 = this.lookFor_1 + 1 | 0;
      }
      this.camera_1.tick_pmio1f_k$();
      return Unit_instance;
    }
    this.now_1 = this.now_1 + 1 | 0;
    if (this.state_1.equals(State_PLAY_getInstance())) {
      this.playTicks_1 = this.playTicks_1 + 1 | 0;
    }
    glide(this);
    if (this.state_1.equals(State_FALLEN_getInstance()) ? (this.now_1 - this.fellAt_1 | 0) >= 250 : false) {
      getUp(this);
    }
    if (this.get_stopped_twbk0s_k$()) {
      var tmp8_iterator = this.sauls_1.iterator_jk1svi_k$();
      while (tmp8_iterator.hasNext_bitz1p_k$()) {
        var s = tmp8_iterator.next_20eer_k$();
        if (s.hitAt_1 < 0) {
          s.born_1 = s.born_1 + 1 | 0;
        }
      }
      var tmp11_iterator = this.spears_1.iterator_jk1svi_k$();
      while (tmp11_iterator.hasNext_bitz1p_k$()) {
        var s_0 = tmp11_iterator.next_20eer_k$();
        s_0.born_1 = s_0.born_1 + 1 | 0;
      }
    } else if (!this.state_1.equals(State_WAIT_getInstance()) ? !this.state_1.equals(State_OVER_getInstance()) : false) {
      spearTick(this);
    }
    stoneTick(this);
    thingsTick(this);
    this.camera_1.tick_pmio1f_k$();
  };
  protoOf(JourneyGame).distance_jqckuj_k$ = function (x, y) {
    // Inline function 'kotlin.math.sqrt' call
    var x_0 = (x - this.headX_1) * (x - this.headX_1) + (y - this.headY_1) * (y - this.headY_1);
    return Math.sqrt(x_0);
  };
  function get_UP() {
    return UP;
  }
  var UP;
  function get_RIGHT() {
    return RIGHT;
  }
  var RIGHT;
  function get_DOWN() {
    return DOWN;
  }
  var DOWN;
  function get_LEFT() {
    return LEFT;
  }
  var LEFT;
  function dx(d) {
    switch (d) {
      case 1:
        return 1;
      case 3:
        return -1;
      default:
        return 0;
    }
  }
  function dy(d) {
    switch (d) {
      case 2:
        return 1;
      case 0:
        return -1;
      default:
        return 0;
    }
  }
  function get_SOLID() {
    return SOLID;
  }
  var SOLID;
  function get_FLOOR() {
    return FLOOR;
  }
  var FLOOR;
  function get_GAP() {
    return GAP;
  }
  var GAP;
  function Spec(kind, args, opts, zone) {
    this.kind_1 = kind;
    this.args_1 = args;
    this.opts_1 = opts;
    this.zone_1 = zone;
  }
  protoOf(Spec).int_hxmlc9_k$ = function (i) {
    return toInt(this.args_1.get_c1px32_k$(i));
  };
  protoOf(Spec).cx_aasb0d_k$ = function (i) {
    return this.int_hxmlc9_k$(i) + this.zone_1.x0__1 | 0;
  };
  protoOf(Spec).cy_9yoela_k$ = function (i) {
    return this.int_hxmlc9_k$(i);
  };
  protoOf(Spec).toX_mvo0vv_k$ = function (i) {
    var tmp0_safe_receiver = this.opts_1.get_wei43m_k$('to');
    var tmp;
    if (tmp0_safe_receiver == null) {
      tmp = null;
    } else {
      // Inline function 'kotlin.let' call
      // Inline function 'kotlin.contracts.contract' call
      // Inline function 'com.davidsnake.game.journey.Spec.toX.<anonymous>' call
      tmp = toInt(substringBefore(tmp0_safe_receiver, _Char___init__impl__6a9atx(44))) + this.zone_1.x0__1 | 0;
    }
    var tmp1_elvis_lhs = tmp;
    return tmp1_elvis_lhs == null ? this.cx_aasb0d_k$(i) : tmp1_elvis_lhs;
  };
  protoOf(Spec).toY_n7rxay_k$ = function (i) {
    var tmp0_safe_receiver = this.opts_1.get_wei43m_k$('to');
    var tmp1_safe_receiver = tmp0_safe_receiver == null ? null : substringAfter(tmp0_safe_receiver, _Char___init__impl__6a9atx(44));
    var tmp2_elvis_lhs = tmp1_safe_receiver == null ? null : toInt(tmp1_safe_receiver);
    return tmp2_elvis_lhs == null ? this.cy_9yoela_k$(i) : tmp2_elvis_lhs;
  };
  protoOf(Spec).num_9cuaqa_k$ = function (key, def) {
    var tmp0_safe_receiver = this.opts_1.get_wei43m_k$(key);
    var tmp1_elvis_lhs = tmp0_safe_receiver == null ? null : toDouble(tmp0_safe_receiver);
    return tmp1_elvis_lhs == null ? def : tmp1_elvis_lhs;
  };
  protoOf(Spec).has_5057c0_k$ = function (word) {
    var tmp;
    if (this.args_1.contains_aljjnj_k$(word)) {
      tmp = true;
    } else {
      // Inline function 'kotlin.collections.contains' call
      // Inline function 'kotlin.collections.containsKey' call
      var this_0 = this.opts_1;
      tmp = (isInterface(this_0, Map_0) ? this_0 : THROW_CCE()).containsKey_aw81wo_k$(word);
    }
    return tmp;
  };
  function Zone(name, titleEn, titleHe, x0, w, onGround, onGap, wear) {
    this.name_1 = name;
    this.titleEn_1 = titleEn;
    this.titleHe_1 = titleHe;
    this.x0__1 = x0;
    this.w_1 = w;
    this.onGround_1 = onGround;
    this.onGap_1 = onGap;
    this.wear_1 = wear;
  }
  function JourneyMap$Companion$load$Raw(name, title, w, h, rows, things, saul, wear) {
    this.name_1 = name;
    this.title_1 = title;
    this.w_1 = w;
    this.h_1 = h;
    this.rows_1 = rows;
    this.things_1 = things;
    this.saul_1 = saul;
    this.wear_1 = wear;
  }
  function Companion_18() {
  }
  protoOf(Companion_18).sum_c4ofgp_k$ = function (files) {
    var h = 7;
    var tmp0_iterator = files.iterator_jk1svi_k$();
    while (tmp0_iterator.hasNext_bitz1p_k$()) {
      var f = tmp0_iterator.next_20eer_k$();
      var inductionVariable = 0;
      var last = f.length;
      while (inductionVariable < last) {
        var c = charSequenceGet(f, inductionVariable);
        inductionVariable = inductionVariable + 1 | 0;
        var tmp = imul(h, 31);
        // Inline function 'kotlin.code' call
        h = tmp + Char__toInt_impl_vasixd(c) | 0;
      }
    }
    // Inline function 'kotlin.toUInt' call
    var this_0 = h;
    var tmp$ret$1 = _UInt___init__impl__l7qpdl(this_0);
    return toString_4(tmp$ret$1, 16);
  };
  protoOf(Companion_18).load_cwrmqs_k$ = function (files) {
    // Inline function 'kotlin.collections.map' call
    // Inline function 'kotlin.collections.mapTo' call
    var destination = ArrayList_init_$Create$_0(collectionSizeOrDefault(files, 10));
    var tmp0_iterator = files.iterator_jk1svi_k$();
    while (tmp0_iterator.hasNext_bitz1p_k$()) {
      var item = tmp0_iterator.next_20eer_k$();
      // Inline function 'com.davidsnake.game.journey.Companion.load.<anonymous>' call
      // Inline function 'kotlin.collections.map' call
      var this_0 = split(item, charArrayOf([_Char___init__impl__6a9atx(10)]));
      // Inline function 'kotlin.collections.mapTo' call
      var destination_0 = ArrayList_init_$Create$_0(collectionSizeOrDefault(this_0, 10));
      var tmp0_iterator_0 = this_0.iterator_jk1svi_k$();
      while (tmp0_iterator_0.hasNext_bitz1p_k$()) {
        var item_0 = tmp0_iterator_0.next_20eer_k$();
        // Inline function 'com.davidsnake.game.journey.Companion.load.<anonymous>.<anonymous>' call
        var tmp$ret$0 = trimEnd(item_0, charArrayOf([_Char___init__impl__6a9atx(13)]));
        destination_0.add_utx5q5_k$(tmp$ret$0);
      }
      var lines = destination_0;
      var name = '?';
      var title = '|';
      var saul = listOf_0(['plain', '-']);
      var wear = '';
      var w = 0;
      var h = 0;
      var rows = ArrayList_init_$Create$();
      var things = ArrayList_init_$Create$();
      var i = 0;
      while (i < lines.get_size_woubt6_k$()) {
        var tmp0 = i;
        i = tmp0 + 1 | 0;
        var line = lines.get_c1px32_k$(tmp0);
        if (!(startsWith(line, '#') ? true : isBlank(line)))
          if (startsWith(line, 'name:')) {
            // Inline function 'kotlin.text.trim' call
            // Inline function 'kotlin.text.substring' call
            // Inline function 'kotlin.js.asDynamic' call
            var this_1 = line.substring(5);
            name = toString_1(trim(isCharSequence(this_1) ? this_1 : THROW_CCE()));
          } else if (startsWith(line, 'title:')) {
            // Inline function 'kotlin.text.trim' call
            // Inline function 'kotlin.text.substring' call
            // Inline function 'kotlin.js.asDynamic' call
            var this_2 = line.substring(6);
            title = toString_1(trim(isCharSequence(this_2) ? this_2 : THROW_CCE()));
          } else if (startsWith(line, 'saul:')) {
            // Inline function 'kotlin.text.trim' call
            // Inline function 'kotlin.text.substring' call
            // Inline function 'kotlin.js.asDynamic' call
            var this_3 = line.substring(5);
            var tmp$ret$11 = toString_1(trim(isCharSequence(this_3) ? this_3 : THROW_CCE()));
            saul = split(tmp$ret$11, charArrayOf([_Char___init__impl__6a9atx(32)]));
          } else if (startsWith(line, 'wear:')) {
            // Inline function 'kotlin.text.trim' call
            // Inline function 'kotlin.text.substring' call
            // Inline function 'kotlin.js.asDynamic' call
            var this_4 = line.substring(5);
            wear = toString_1(trim(isCharSequence(this_4) ? this_4 : THROW_CCE()));
          } else if (startsWith(line, 'size:')) {
            // Inline function 'kotlin.text.trim' call
            // Inline function 'kotlin.text.substring' call
            // Inline function 'kotlin.js.asDynamic' call
            var this_5 = line.substring(5);
            var tmp$ret$17 = toString_1(trim(isCharSequence(this_5) ? this_5 : THROW_CCE()));
            var p = split(tmp$ret$17, charArrayOf([_Char___init__impl__6a9atx(32)]));
            w = toInt(p.get_c1px32_k$(0));
            h = toInt(p.get_c1px32_k$(1));
          } else if (startsWith(line, 'grid:')) {
            // Inline function 'kotlin.repeat' call
            var times = h;
            // Inline function 'kotlin.contracts.contract' call
            var inductionVariable = 0;
            if (inductionVariable < times)
              do {
                var index = inductionVariable;
                inductionVariable = inductionVariable + 1 | 0;
                // Inline function 'com.davidsnake.game.journey.Companion.load.<anonymous>.<anonymous>' call
                var tmp0_0 = i;
                i = tmp0_0 + 1 | 0;
                rows.add_utx5q5_k$(padEnd(lines.get_c1px32_k$(tmp0_0), w));
              }
               while (inductionVariable < times);
          } else if (!startsWith(line, 'things:')) {
            // Inline function 'kotlin.text.trim' call
            var tmp$ret$18 = toString_1(trim(isCharSequence(line) ? line : THROW_CCE()));
            things.add_utx5q5_k$(tmp$ret$18);
          }
      }
      // Inline function 'kotlin.require' call
      var tmp;
      if (rows.get_size_woubt6_k$() === h) {
        var tmp$ret$19;
        $l$block_0: {
          // Inline function 'kotlin.collections.all' call
          var tmp_0;
          if (isInterface(rows, Collection)) {
            tmp_0 = rows.isEmpty_y1axqb_k$();
          } else {
            tmp_0 = false;
          }
          if (tmp_0) {
            tmp$ret$19 = true;
            break $l$block_0;
          }
          var tmp0_iterator_1 = rows.iterator_jk1svi_k$();
          while (tmp0_iterator_1.hasNext_bitz1p_k$()) {
            var element = tmp0_iterator_1.next_20eer_k$();
            // Inline function 'com.davidsnake.game.journey.Companion.load.<anonymous>.<anonymous>' call
            if (!(element.length === w)) {
              tmp$ret$19 = false;
              break $l$block_0;
            }
          }
          tmp$ret$19 = true;
        }
        tmp = tmp$ret$19;
      } else {
        tmp = false;
      }
      // Inline function 'kotlin.contracts.contract' call
      if (!tmp) {
        // Inline function 'com.davidsnake.game.journey.Companion.load.<anonymous>.<anonymous>' call
        var message = 'bad grid in zone ' + name;
        throw IllegalArgumentException_init_$Create$_0(toString_1(message));
      }
      var tmp$ret$22 = new JourneyMap$Companion$load$Raw(name, title, w, h, rows, things, saul, wear);
      destination.add_utx5q5_k$(tmp$ret$22);
    }
    var raws = destination;
    var h_0 = raws.get_c1px32_k$(0).h_1;
    // Inline function 'kotlin.require' call
    var tmp$ret$25;
    $l$block_2: {
      // Inline function 'kotlin.collections.all' call
      var tmp_1;
      if (isInterface(raws, Collection)) {
        tmp_1 = raws.isEmpty_y1axqb_k$();
      } else {
        tmp_1 = false;
      }
      if (tmp_1) {
        tmp$ret$25 = true;
        break $l$block_2;
      }
      var tmp0_iterator_2 = raws.iterator_jk1svi_k$();
      while (tmp0_iterator_2.hasNext_bitz1p_k$()) {
        var element_0 = tmp0_iterator_2.next_20eer_k$();
        // Inline function 'com.davidsnake.game.journey.Companion.load.<anonymous>' call
        if (!(element_0.h_1 === h_0)) {
          tmp$ret$25 = false;
          break $l$block_2;
        }
      }
      tmp$ret$25 = true;
    }
    // Inline function 'kotlin.contracts.contract' call
    if (!tmp$ret$25) {
      // Inline function 'com.davidsnake.game.journey.Companion.load.<anonymous>' call
      var message_0 = 'zones differ in height';
      throw IllegalArgumentException_init_$Create$_0(toString_1(message_0));
    }
    // Inline function 'kotlin.require' call
    var tmp$ret$28;
    $l$block_4: {
      // Inline function 'kotlin.collections.all' call
      var tmp_2;
      if (isInterface(raws, Collection)) {
        tmp_2 = raws.isEmpty_y1axqb_k$();
      } else {
        tmp_2 = false;
      }
      if (tmp_2) {
        tmp$ret$28 = true;
        break $l$block_4;
      }
      var tmp0_iterator_3 = raws.iterator_jk1svi_k$();
      while (tmp0_iterator_3.hasNext_bitz1p_k$()) {
        var element_1 = tmp0_iterator_3.next_20eer_k$();
        // Inline function 'com.davidsnake.game.journey.Companion.load.<anonymous>' call
        Companion_getInstance_21();
        if (!((element_1.w_1 % 20 | 0) === 0)) {
          tmp$ret$28 = false;
          break $l$block_4;
        }
      }
      tmp$ret$28 = true;
    }
    // Inline function 'kotlin.contracts.contract' call
    if (!tmp$ret$28) {
      // Inline function 'com.davidsnake.game.journey.Companion.load.<anonymous>' call
      var message_1 = 'a zone is a whole number of slices wide';
      throw IllegalArgumentException_init_$Create$_0(toString_1(message_1));
    }
    // Inline function 'kotlin.collections.sumOf' call
    var sum = 0;
    var tmp0_iterator_4 = raws.iterator_jk1svi_k$();
    while (tmp0_iterator_4.hasNext_bitz1p_k$()) {
      var element_2 = tmp0_iterator_4.next_20eer_k$();
      var tmp_3 = sum;
      // Inline function 'com.davidsnake.game.journey.Companion.load.<anonymous>' call
      sum = tmp_3 + element_2.w_1 | 0;
    }
    var total = sum;
    var tile = new Int8Array(imul(total, h_0));
    var zones = ArrayList_init_$Create$();
    var specs = ArrayList_init_$Create$();
    var x0 = 0;
    var tmp0_iterator_5 = raws.iterator_jk1svi_k$();
    while (tmp0_iterator_5.hasNext_bitz1p_k$()) {
      var r = tmp0_iterator_5.next_20eer_k$();
      var t = split(r.title_1, charArrayOf([_Char___init__impl__6a9atx(124)]));
      var tmp_4 = t.get_c1px32_k$(0);
      // Inline function 'kotlin.collections.getOrElse' call
      var tmp_5;
      if (1 >= 0 ? 1 <= get_lastIndex_1(t) : false) {
        tmp_5 = t.get_c1px32_k$(1);
      } else {
        // Inline function 'com.davidsnake.game.journey.Companion.load.<anonymous>' call
        tmp_5 = t.get_c1px32_k$(0);
      }
      var tmp$ret$34 = tmp_5;
      var z = new Zone(r.name_1, tmp_4, tmp$ret$34, x0, r.w_1, r.saul_1.get_c1px32_k$(0), r.saul_1.get_c1px32_k$(1), r.wear_1);
      zones.add_utx5q5_k$(z);
      var inductionVariable_0 = 0;
      if (inductionVariable_0 < h_0)
        do {
          var y = inductionVariable_0;
          inductionVariable_0 = inductionVariable_0 + 1 | 0;
          var inductionVariable_1 = 0;
          var last = r.w_1;
          if (inductionVariable_1 < last)
            do {
              var x = inductionVariable_1;
              inductionVariable_1 = inductionVariable_1 + 1 | 0;
              var tmp_6 = (imul(y, total) + x0 | 0) + x | 0;
              var tmp3_subject = charSequenceGet(r.rows_1.get_c1px32_k$(y), x);
              tile[tmp_6] = tmp3_subject === _Char___init__impl__6a9atx(46) ? 1 : tmp3_subject === _Char___init__impl__6a9atx(126) ? 2 : 0;
            }
             while (inductionVariable_1 < last);
        }
         while (inductionVariable_0 < h_0);
      var tmp4_iterator = r.things_1.iterator_jk1svi_k$();
      while (tmp4_iterator.hasNext_bitz1p_k$()) {
        var line_0 = tmp4_iterator.next_20eer_k$();
        // Inline function 'kotlin.collections.filter' call
        // Inline function 'kotlin.collections.filterTo' call
        var this_6 = split(line_0, charArrayOf([_Char___init__impl__6a9atx(32)]));
        var destination_1 = ArrayList_init_$Create$();
        var tmp0_iterator_6 = this_6.iterator_jk1svi_k$();
        while (tmp0_iterator_6.hasNext_bitz1p_k$()) {
          var element_3 = tmp0_iterator_6.next_20eer_k$();
          // Inline function 'com.davidsnake.game.journey.Companion.load.<anonymous>' call
          // Inline function 'kotlin.text.isNotEmpty' call
          if (charSequenceLength(element_3) > 0) {
            destination_1.add_utx5q5_k$(element_3);
          }
        }
        var words = destination_1;
        var opts = HashMap_init_$Create$();
        var args = ArrayList_init_$Create$();
        var tmp5_iterator = drop(words, 1).iterator_jk1svi_k$();
        while (tmp5_iterator.hasNext_bitz1p_k$()) {
          var word = tmp5_iterator.next_20eer_k$();
          var eq = indexOf_2(word, _Char___init__impl__6a9atx(61));
          if (eq > 0) {
            // Inline function 'kotlin.collections.set' call
            // Inline function 'kotlin.text.substring' call
            // Inline function 'kotlin.js.asDynamic' call
            var key = word.substring(0, eq);
            // Inline function 'kotlin.text.substring' call
            var startIndex = eq + 1 | 0;
            // Inline function 'kotlin.js.asDynamic' call
            var value = word.substring(startIndex);
            opts.put_4fpzoq_k$(key, value);
          } else {
            args.add_utx5q5_k$(word);
          }
        }
        specs.add_utx5q5_k$(new Spec(words.get_c1px32_k$(0), args, opts, z));
      }
      x0 = x0 + r.w_1 | 0;
    }
    return new JourneyMap(total, h_0, tile, zones, specs);
  };
  var Companion_instance_18;
  function Companion_getInstance_18() {
    return Companion_instance_18;
  }
  function JourneyMap(w, h, tile, zones, specs) {
    this.w_1 = w;
    this.h_1 = h;
    this.tile_1 = tile;
    this.zones_1 = zones;
    this.specs_1 = specs;
  }
  protoOf(JourneyMap).inside_c6756s_k$ = function (x, y) {
    return (0 <= x ? x < this.w_1 : false) ? 0 <= y ? y < this.h_1 : false : false;
  };
  protoOf(JourneyMap).at_iibvv1_k$ = function (x, y) {
    return this.inside_c6756s_k$(x, y) ? this.tile_1[imul(y, this.w_1) + x | 0] : 0;
  };
  protoOf(JourneyMap).zoneAt_6l0jg9_k$ = function (x) {
    var tmp$ret$1;
    $l$block: {
      // Inline function 'kotlin.collections.lastOrNull' call
      var this_0 = this.zones_1;
      var iterator = this_0.listIterator_70e65o_k$(this_0.get_size_woubt6_k$());
      while (iterator.hasPrevious_qh0629_k$()) {
        var element = iterator.previous_l2dfd5_k$();
        // Inline function 'com.davidsnake.game.journey.JourneyMap.zoneAt.<anonymous>' call
        if (x >= element.x0__1) {
          tmp$ret$1 = element;
          break $l$block;
        }
      }
      tmp$ret$1 = null;
    }
    var tmp0_elvis_lhs = tmp$ret$1;
    return tmp0_elvis_lhs == null ? this.zones_1.get_c1px32_k$(0) : tmp0_elvis_lhs;
  };
  protoOf(JourneyMap).sliceName_xeut1h_k$ = function (i) {
    Companion_getInstance_21();
    var x = imul(i, 20);
    if (x < 0 ? true : x >= this.w_1)
      return null;
    var z = this.zoneAt_6l0jg9_k$(x);
    var tmp = x - z.x0__1 | 0;
    Companion_getInstance_21();
    return z.name_1 + '_' + (tmp / 20 | 0);
  };
  function Companion_19() {
  }
  protoOf(Companion_19).of_5gnbr7_k$ = function (text) {
    // Inline function 'kotlin.text.trim' call
    var tmp$ret$0 = toString_1(trim(isCharSequence(text) ? text : THROW_CCE()));
    var w = split(tmp$ret$0, charArrayOf([_Char___init__impl__6a9atx(32)]));
    // Inline function 'kotlin.text.isEmpty' call
    var this_0 = w.get_c1px32_k$(0);
    if (charSequenceLength(this_0) === 0)
      return new Start();
    // Inline function 'kotlin.collections.associate' call
    var this_1 = drop(w, 1);
    var capacity = coerceAtLeast(mapCapacity(collectionSizeOrDefault(this_1, 10)), 16);
    // Inline function 'kotlin.collections.associateTo' call
    var destination = LinkedHashMap_init_$Create$_0(capacity);
    var tmp0_iterator = this_1.iterator_jk1svi_k$();
    while (tmp0_iterator.hasNext_bitz1p_k$()) {
      var element = tmp0_iterator.next_20eer_k$();
      // Inline function 'kotlin.collections.plusAssign' call
      // Inline function 'com.davidsnake.game.journey.Companion.of.<anonymous>' call
      var pair = to(substringBefore(element, _Char___init__impl__6a9atx(61)), substringAfter(element, _Char___init__impl__6a9atx(61), ''));
      destination.put_4fpzoq_k$(pair.first_1, pair.second_1);
    }
    var n = destination;
    var tmp0_safe_receiver = n.get_wei43m_k$('n');
    var tmp1_elvis_lhs = tmp0_safe_receiver == null ? null : toIntOrNull(tmp0_safe_receiver);
    var tmp = tmp1_elvis_lhs == null ? 5 : tmp1_elvis_lhs;
    var tmp2_safe_receiver = n.get_wei43m_k$('s');
    var tmp3_elvis_lhs = tmp2_safe_receiver == null ? null : toIntOrNull(tmp2_safe_receiver);
    var tmp_0 = tmp3_elvis_lhs == null ? 20 : tmp3_elvis_lhs;
    // Inline function 'kotlin.collections.mapNotNull' call
    var tmp4_elvis_lhs = n.get_wei43m_k$('t');
    // Inline function 'kotlin.collections.mapNotNullTo' call
    var this_2 = split(tmp4_elvis_lhs == null ? '' : tmp4_elvis_lhs, charArrayOf([_Char___init__impl__6a9atx(46)]));
    var destination_0 = ArrayList_init_$Create$();
    // Inline function 'kotlin.collections.forEach' call
    var tmp0_iterator_0 = this_2.iterator_jk1svi_k$();
    while (tmp0_iterator_0.hasNext_bitz1p_k$()) {
      var element_0 = tmp0_iterator_0.next_20eer_k$();
      // Inline function 'kotlin.collections.mapNotNullTo.<anonymous>' call
      // Inline function 'com.davidsnake.game.journey.Companion.of.<anonymous>' call
      var tmp0_safe_receiver_0 = toIntOrNull(element_0);
      if (tmp0_safe_receiver_0 == null)
        null;
      else {
        // Inline function 'kotlin.let' call
        // Inline function 'kotlin.contracts.contract' call
        destination_0.add_utx5q5_k$(tmp0_safe_receiver_0);
      }
    }
    var tmp_1 = destination_0;
    var tmp_2 = w.get_c1px32_k$(0);
    var tmp5_elvis_lhs = n.get_wei43m_k$('z');
    var tmp_3 = tmp5_elvis_lhs == null ? '' : tmp5_elvis_lhs;
    var tmp6_safe_receiver = n.get_wei43m_k$('p');
    var tmp7_elvis_lhs = tmp6_safe_receiver == null ? null : toIntOrNull(tmp6_safe_receiver);
    var tmp_4 = imul(tmp7_elvis_lhs == null ? 0 : tmp7_elvis_lhs, 2000);
    var tmp8_safe_receiver = n.get_wei43m_k$('f');
    var tmp9_elvis_lhs = tmp8_safe_receiver == null ? null : toIntOrNull(tmp8_safe_receiver);
    var tmp_5 = tmp9_elvis_lhs == null ? 0 : tmp9_elvis_lhs;
    var tmp10_safe_receiver = n.get_wei43m_k$('h');
    var tmp11_elvis_lhs = tmp10_safe_receiver == null ? null : toIntOrNull(tmp10_safe_receiver);
    return new Start(-1, tmp, tmp_0, tmp_1, tmp_2, tmp_3, new Earlier(tmp_4, tmp_5, tmp11_elvis_lhs == null ? 0 : tmp11_elvis_lhs));
  };
  var Companion_instance_19;
  function Companion_getInstance_19() {
    return Companion_instance_19;
  }
  function Start(at, notes, score, taken, place, zones, earlier) {
    at = at === VOID ? -1 : at;
    notes = notes === VOID ? -1 : notes;
    score = score === VOID ? 0 : score;
    taken = taken === VOID ? emptyList() : taken;
    place = place === VOID ? '' : place;
    zones = zones === VOID ? '' : zones;
    earlier = earlier === VOID ? new Earlier() : earlier;
    this.at_1 = at;
    this.notes_1 = notes;
    this.score_1 = score;
    this.taken_1 = taken;
    this.place_1 = place;
    this.zones_1 = zones;
    this.earlier_1 = earlier;
  }
  function Companion_20() {
    Companion_instance_20 = this;
    this.VIEW_W_1 = 33.0;
    this.VIEW_H_1 = 15.0;
    this.SET_OFF_DP_1 = 20.0;
    this.TEN_1 = 2000;
    this.TAP_MS_1 = new Long(300, 0);
    this.TAP_DP_1 = 12.0;
    this.DOUBLE_MIN_MS_1 = new Long(70, 0);
    this.DOUBLE_MS_1 = new Long(300, 0);
    this.DOUBLE_DP_1 = 15.0;
  }
  var Companion_instance_20;
  function Companion_getInstance_20() {
    if (Companion_instance_20 == null)
      new Companion_20();
    return Companion_instance_20;
  }
  function roomNamed($this, name, first) {
    // Inline function 'kotlin.let' call
    var tmp$ret$1;
    $l$block: {
      // Inline function 'kotlin.collections.indexOfFirst' call
      var index = 0;
      var tmp0_iterator = $this.game_1.rooms_1.iterator_jk1svi_k$();
      while (tmp0_iterator.hasNext_bitz1p_k$()) {
        var item = tmp0_iterator.next_20eer_k$();
        // Inline function 'com.davidsnake.game.journey.JourneySession.roomNamed.<anonymous>' call
        if (item.name_1 === name) {
          tmp$ret$1 = index;
          break $l$block;
        }
        index = index + 1 | 0;
      }
      tmp$ret$1 = -1;
    }
    // Inline function 'kotlin.contracts.contract' call
    // Inline function 'com.davidsnake.game.journey.JourneySession.roomNamed.<anonymous>' call
    var it = tmp$ret$1;
    return it < 0 ? -1 : first + it | 0;
  }
  function afresh($this) {
    $this.far_1 = 0.0;
    $this.recognizer_1 = new LearnedRecognizer(VOID, VOID, new Reading());
    if ($this.inStroke_1) {
      $this.fx_1 = $this.qx_1 / 10.0;
      $this.fy_1 = $this.qy_1 / 10.0;
      $this.told_1 = false;
      $this.recognizer_1.down_557bvy_k$($this.lastT_1, $this.fx_1, $this.fy_1);
    }
  }
  function q($this, v) {
    // Inline function 'kotlin.math.floor' call
    var x = v * 10 + 0.5;
    var tmp$ret$0 = Math.floor(x);
    return numberToInt(tmp$ret$0);
  }
  function point($this, t, x, y) {
    // Inline function 'kotlin.text.isNotEmpty' call
    var this_0 = $this.pts_1;
    if (charSequenceLength(this_0) > 0) {
      $this.pts_1.append_58al37_k$(_Char___init__impl__6a9atx(59));
    }
    $this.qx_1 = q($this, x);
    $this.qy_1 = q($this, y);
    $this.pts_1.append_cu3spi_k$(t.minus_eruey4_k$($this.ptT_1)).append_58al37_k$(_Char___init__impl__6a9atx(44)).append_uppzia_k$($this.qx_1).append_58al37_k$(_Char___init__impl__6a9atx(44)).append_uppzia_k$($this.qy_1);
    $this.ptT_1 = t;
    var tmp = $this;
    // Inline function 'kotlin.comparisons.maxOf' call
    var a = $this.span_1;
    // Inline function 'kotlin.math.hypot' call
    var x_0 = x - $this.x0__1;
    var y_0 = y - $this.y0__1;
    var b = hypot(x_0, y_0);
    tmp.span_1 = Math.max(a, b);
    var tmp_0 = $this;
    // Inline function 'kotlin.comparisons.maxOf' call
    var a_0 = $this.far_1;
    // Inline function 'kotlin.math.hypot' call
    var x_1 = x - $this.fx_1;
    var y_1 = y - $this.fy_1;
    var b_0 = hypot(x_1, y_1);
    tmp_0.far_1 = Math.max(a_0, b_0);
  }
  function sam$kotlin_Comparator$0(function_0) {
    this.function_1 = function_0;
  }
  protoOf(sam$kotlin_Comparator$0).compare_bczr_k$ = function (a, b) {
    return this.function_1(a, b);
  };
  protoOf(sam$kotlin_Comparator$0).compare = function (a, b) {
    return this.compare_bczr_k$(a, b);
  };
  function JourneySession$info$1(this$0) {
    this.this$0__1 = this$0;
  }
  protoOf(JourneySession$info$1).get_heading_ef28ex_k$ = function () {
    return this.this$0__1.game_1.get_intendedDir_cviupz_k$();
  };
  protoOf(JourneySession$info$1).get_hasTail_cshnoh_k$ = function () {
    return this.this$0__1.game_1.get_hasTail_cshnoh_k$();
  };
  protoOf(JourneySession$info$1).room_7u410d_k$ = function (dir) {
    return this.this$0__1.game_1.room_7u410d_k$(dir);
  };
  protoOf(JourneySession$info$1).get_keepsTurns_g9nfht_k$ = function () {
    return true;
  };
  function JourneySession$chapters$lambda(this$0) {
    return function (a, b) {
      // Inline function 'kotlin.comparisons.compareValuesBy' call
      // Inline function 'com.davidsnake.game.journey.JourneySession.chapters.<anonymous>.<anonymous>.<anonymous>' call
      var tmp = this$0.game_1.goalAt_ichqze_k$(b.px_1, b.py_1);
      // Inline function 'com.davidsnake.game.journey.JourneySession.chapters.<anonymous>.<anonymous>.<anonymous>' call
      var tmp$ret$1 = this$0.game_1.goalAt_ichqze_k$(a.px_1, a.py_1);
      return compareValues(tmp, tmp$ret$1);
    };
  }
  function JourneySession(files, seed, from, how, version, wall, lab) {
    Companion_getInstance_20();
    this.seed_1 = seed;
    this.from_1 = from;
    this.lab_1 = lab;
    this.game_1 = new JourneyGame(Companion_instance_18.load_cwrmqs_k$(files), this.seed_1, 33.0, 15.0);
    this.scene_1 = new Scene(this.game_1);
    this.recognizer_1 = new LearnedRecognizer(VOID, VOID, new Reading());
    var tmp = this;
    tmp.info_1 = new JourneySession$info$1(this);
    var tmp_0 = this;
    // Inline function 'kotlin.collections.mapNotNull' call
    // Inline function 'kotlin.collections.mapNotNullTo' call
    var this_0 = this.game_1.map_1.zones_1;
    var destination = ArrayList_init_$Create$();
    // Inline function 'kotlin.collections.forEach' call
    var tmp0_iterator = this_0.iterator_jk1svi_k$();
    while (tmp0_iterator.hasNext_bitz1p_k$()) {
      var element = tmp0_iterator.next_20eer_k$();
      // Inline function 'kotlin.collections.mapNotNullTo.<anonymous>' call
      // Inline function 'com.davidsnake.game.journey.JourneySession.chapters.<anonymous>' call
      var tmp$ret$1;
      $l$block: {
        // Inline function 'kotlin.collections.firstOrNull' call
        var tmp0_iterator_0 = this.game_1.lamps_1.iterator_jk1svi_k$();
        while (tmp0_iterator_0.hasNext_bitz1p_k$()) {
          var element_0 = tmp0_iterator_0.next_20eer_k$();
          // Inline function 'com.davidsnake.game.journey.JourneySession.chapters.<anonymous>.<anonymous>' call
          var containsLower = element.x0__1;
          var containsUpper = element.x0__1 + element.w_1 | 0;
          var containsArg = element_0.x_1;
          if (containsLower <= containsArg ? containsArg < containsUpper : false) {
            tmp$ret$1 = element_0;
            break $l$block;
          }
        }
        tmp$ret$1 = null;
      }
      var tmp0_safe_receiver = tmp$ret$1;
      var tmp_1;
      if (tmp0_safe_receiver == null) {
        tmp_1 = null;
      } else {
        // Inline function 'kotlin.let' call
        // Inline function 'kotlin.contracts.contract' call
        // Inline function 'com.davidsnake.game.journey.JourneySession.chapters.<anonymous>.<anonymous>' call
        var tmp_2 = this.game_1.nameOf_tm9s3b_k$(tmp0_safe_receiver);
        // Inline function 'kotlin.collections.map' call
        // Inline function 'kotlin.collections.sortedByDescending' call
        // Inline function 'kotlin.collections.filter' call
        // Inline function 'kotlin.collections.filterTo' call
        var this_1 = this.game_1.rooms_1;
        var destination_0 = ArrayList_init_$Create$();
        var tmp0_iterator_1 = this_1.iterator_jk1svi_k$();
        while (tmp0_iterator_1.hasNext_bitz1p_k$()) {
          var element_1 = tmp0_iterator_1.next_20eer_k$();
          // Inline function 'com.davidsnake.game.journey.JourneySession.chapters.<anonymous>.<anonymous>.<anonymous>' call
          var containsLower_0 = element.x0__1;
          var containsUpper_0 = element.x0__1 + element.w_1 | 0;
          var containsArg_0 = element_1.x0__1;
          if (containsLower_0 <= containsArg_0 ? containsArg_0 < containsUpper_0 : false) {
            destination_0.add_utx5q5_k$(element_1);
          }
        }
        // Inline function 'kotlin.comparisons.compareByDescending' call
        var tmp_3 = JourneySession$chapters$lambda(this);
        var tmp$ret$5 = new sam$kotlin_Comparator$0(tmp_3);
        var this_2 = sortedWith(destination_0, tmp$ret$5);
        // Inline function 'kotlin.collections.mapTo' call
        var destination_1 = ArrayList_init_$Create$_0(collectionSizeOrDefault(this_2, 10));
        var tmp0_iterator_2 = this_2.iterator_jk1svi_k$();
        while (tmp0_iterator_2.hasNext_bitz1p_k$()) {
          var item = tmp0_iterator_2.next_20eer_k$();
          // Inline function 'com.davidsnake.game.journey.JourneySession.chapters.<anonymous>.<anonymous>.<anonymous>' call
          var tmp$ret$7 = 'room:' + item.name_1;
          destination_1.add_utx5q5_k$(tmp$ret$7);
        }
        tmp_1 = new Triple(tmp_2, element, destination_1);
      }
      var tmp0_safe_receiver_0 = tmp_1;
      if (tmp0_safe_receiver_0 == null)
        null;
      else {
        // Inline function 'kotlin.let' call
        // Inline function 'kotlin.contracts.contract' call
        destination.add_utx5q5_k$(tmp0_safe_receiver_0);
      }
    }
    tmp_0.chapters_1 = destination;
    this.onMark_1 = null;
    this.marks_1 = 0;
    this.over_1 = false;
    this.sum_1 = Companion_instance_18.sum_c4ofgp_k$(files);
    var tmp_4 = this;
    var tmp_5;
    // Inline function 'kotlin.text.isEmpty' call
    var this_3 = this.from_1.place_1;
    if (charSequenceLength(this_3) === 0) {
      tmp_5 = this.from_1.at_1;
    } else {
      if (startsWith(this.from_1.place_1, 'room:')) {
        // Inline function 'kotlin.text.substring' call
        // Inline function 'kotlin.js.asDynamic' call
        var tmp_6 = this.from_1.place_1.substring(5);
        tmp_5 = roomNamed(this, tmp_6, 1000);
      } else {
        if (startsWith(this.from_1.place_1, 'past:')) {
          // Inline function 'kotlin.text.substring' call
          // Inline function 'kotlin.js.asDynamic' call
          var tmp_7 = this.from_1.place_1.substring(5);
          tmp_5 = roomNamed(this, tmp_7, 2000);
        } else {
          tmp_5 = this.game_1.lampNamed_fz4ntl_k$(this.from_1.place_1);
        }
      }
    }
    tmp_4.at_1 = tmp_5;
    var tmp_8;
    if (this.at_1 < 0) {
      // Inline function 'kotlin.text.isNotEmpty' call
      var this_4 = this.from_1.place_1;
      tmp_8 = charSequenceLength(this_4) > 0;
    } else {
      tmp_8 = false;
    }
    var fresh = tmp_8;
    var tmp_9;
    var tmp_10;
    if (fresh) {
      tmp_10 = true;
    } else {
      var tmp_11;
      // Inline function 'kotlin.text.isNotEmpty' call
      var this_5 = this.from_1.zones_1;
      if (charSequenceLength(this_5) > 0) {
        tmp_11 = !(this.from_1.zones_1 === this.sum_1);
      } else {
        tmp_11 = false;
      }
      tmp_10 = tmp_11;
    }
    if (tmp_10) {
      tmp_9 = emptyList();
    } else {
      tmp_9 = this.from_1.taken_1;
    }
    var taken = tmp_9;
    var notes = fresh ? -1 : this.from_1.notes_1;
    var score = this.at_1 < 0 ? numberToInt(how.get_6bo4tg_k$('first')) : this.from_1.score_1;
    this.lab_1('{"k":"run","v":2,"app":"' + version + '","wall":"' + wall + '","seed":' + this.seed_1 + ',"at":' + this.at_1 + ',"notes":' + notes + ',"score":' + score + ',"taken":"' + joinToString_0(taken, '.') + '","rests":1,"zones":"' + this.sum_1 + '","set":"' + how + '"}');
    this.game_1.set_6wwil8_k$(how);
    this.game_1.begin_c7o8ip_k$(this.at_1, notes, score, taken, true);
    if (!fresh) {
      var tmp_12 = this.scene_1;
      // Inline function 'kotlin.comparisons.maxOf' call
      var b = this.from_1.earlier_1.harps_1 - this.game_1.harpsTaken_1 | 0;
      var tmp$ret$23 = Math.max(0, b);
      tmp_12.earlier_1 = new Earlier(this.from_1.earlier_1.ticks_1, this.from_1.earlier_1.falls_1, tmp$ret$23);
    }
    this.rest_1 = 0.0;
    this.inStroke_1 = false;
    this.told_1 = false;
    this.t0__1 = new Long(0, 0);
    this.n0__1 = 0;
    this.x0__1 = 0.0;
    this.y0__1 = 0.0;
    this.span_1 = 0.0;
    this.fx_1 = 0.0;
    this.fy_1 = 0.0;
    this.far_1 = 0.0;
    this.lastT_1 = new Long(0, 0);
    this.qx_1 = 0;
    this.qy_1 = 0;
    this.ptT_1 = new Long(0, 0);
    this.pts_1 = StringBuilder_init_$Create$_0();
    this.tapUp_1 = new Long(-9999, -1);
    this.tapX_1 = 0.0;
    this.tapY_1 = 0.0;
  }
  protoOf(JourneySession).kept_1yh9a_k$ = function () {
    var tmp0_elvis_lhs = this.game_1.get_lamp_wopoo1_k$();
    var tmp;
    if (tmp0_elvis_lhs == null) {
      return '';
    } else {
      tmp = tmp0_elvis_lhs;
    }
    var l = tmp;
    if ((this.game_1.state_1.equals(State_OVER_getInstance()) ? true : this.game_1.state_1.equals(State_WON_getInstance())) ? true : !(this.game_1.harpRoom_1 == null))
      return '';
    var notes = this.game_1.state_1.equals(State_FALLEN_getInstance()) ? this.game_1.riseNotes_1 : this.game_1.notes_1;
    var score = (this.game_1.state_1.equals(State_FALLEN_getInstance()) ? !this.game_1.get_washed_l9gt53_k$() : false) ? this.game_1.score_1 - this.game_1.riseNotes_1 | 0 : this.game_1.score_1;
    if ((notes + score | 0) === 0 ? this.game_1.state_1.equals(State_FALLEN_getInstance()) : false)
      return '';
    var tmp1_safe_receiver = this.game_1.room_1;
    var tmp_0;
    if (tmp1_safe_receiver == null) {
      tmp_0 = null;
    } else {
      // Inline function 'kotlin.takeIf' call
      // Inline function 'kotlin.contracts.contract' call
      var tmp_1;
      // Inline function 'com.davidsnake.game.journey.JourneySession.kept.<anonymous>' call
      if ((!this.game_1.state_1.equals(State_FALLEN_getInstance()) ? true : this.game_1.get_washed_l9gt53_k$()) ? this.game_1.goalAt_ichqze_k$(tmp1_safe_receiver.px_1, tmp1_safe_receiver.py_1) < this.game_1.goalAt_ichqze_k$(l.x_1, l.y_1) : false) {
        tmp_1 = tmp1_safe_receiver;
      } else {
        tmp_1 = null;
      }
      tmp_0 = tmp_1;
    }
    var r = tmp_0;
    var tmp_2;
    if (r == null) {
      tmp_2 = this.game_1.nameOf_tm9s3b_k$(l);
    } else {
      var containsUpper = this.game_1.goalAt_ichqze_k$(r.ex_1, r.ey_1);
      var containsArg = this.game_1.goalAt_ichqze_k$(this.game_1.get_ox_kntnri_k$(), this.game_1.get_oy_kntnrh_k$());
      if (0 <= containsArg ? containsArg <= containsUpper : false) {
        tmp_2 = 'past:' + r.name_1;
      } else {
        tmp_2 = 'room:' + r.name_1;
      }
    }
    var place = tmp_2;
    // Inline function 'kotlin.collections.filter' call
    // Inline function 'kotlin.collections.filterTo' call
    var this_0 = get_indices_0(this.game_1.harps_1);
    var destination = ArrayList_init_$Create$();
    var tmp0_iterator = this_0.iterator_jk1svi_k$();
    while (tmp0_iterator.hasNext_bitz1p_k$()) {
      var element = tmp0_iterator.next_20eer_k$();
      // Inline function 'com.davidsnake.game.journey.JourneySession.kept.<anonymous>' call
      if (this.game_1.harps_1.get_c1px32_k$(element).taken_1) {
        destination.add_utx5q5_k$(element);
      }
    }
    return place + ' n=' + notes + ' s=' + score + ' t=' + joinToString_0(destination, '.') + ' z=' + this.sum_1 + (' p=' + ((this.scene_1.earlier_1.ticks_1 + this.game_1.playTicks_1 | 0) / 2000 | 0) + ' f=' + (this.scene_1.earlier_1.falls_1 + this.game_1.falls_1 | 0) + ' h=' + (this.scene_1.earlier_1.harps_1 + this.game_1.harpsTaken_1 | 0));
  };
  protoOf(JourneySession).get_world_j0u92h_k$ = function () {
    var tmp0_safe_receiver = this.game_1.get_lamp_wopoo1_k$();
    var tmp;
    if (tmp0_safe_receiver == null) {
      tmp = null;
    } else {
      // Inline function 'kotlin.let' call
      // Inline function 'kotlin.contracts.contract' call
      // Inline function 'com.davidsnake.game.journey.JourneySession.<get-world>.<anonymous>' call
      var tmp$ret$1;
      $l$block: {
        // Inline function 'kotlin.collections.indexOfLast' call
        var this_0 = this.chapters_1;
        var iterator = this_0.listIterator_70e65o_k$(this_0.get_size_woubt6_k$());
        while (iterator.hasPrevious_qh0629_k$()) {
          // Inline function 'com.davidsnake.game.journey.JourneySession.<get-world>.<anonymous>.<anonymous>' call
          var it = iterator.previous_l2dfd5_k$();
          if (it.first_1 === this.game_1.nameOf_tm9s3b_k$(tmp0_safe_receiver) ? true : this.game_1.map_1.zoneAt_6l0jg9_k$(tmp0_safe_receiver.x_1) === it.second_1) {
            tmp$ret$1 = iterator.nextIndex_jshxun_k$();
            break $l$block;
          }
        }
        tmp$ret$1 = -1;
      }
      tmp = tmp$ret$1;
    }
    var tmp1_elvis_lhs = tmp;
    return tmp1_elvis_lhs == null ? -1 : tmp1_elvis_lhs;
  };
  protoOf(JourneySession).set_6wwil8_k$ = function (how) {
    if (how.toString() === this.game_1.how_1.toString())
      return Unit_instance;
    this.lab_1('{"k":"set","n":' + this.game_1.ticks_1 + ',"set":"' + how + '"}');
    this.game_1.set_6wwil8_k$(how);
  };
  protoOf(JourneySession).get_part_wos8qk_k$ = function () {
    var tmp = this.rest_1;
    return tmp / 5;
  };
  protoOf(JourneySession).frame_2u8o21_k$ = function (dtMs, hear) {
    var dt = dtMs > 100.0 ? 100.0 : dtMs;
    var swiped = this.recognizer_1.tick_exdjcp_k$(this.info_1);
    if (this.game_1.get_deaf_woknfz_k$()) {
      afresh(this);
    } else if (!this.game_1.state_1.equals(State_FALLEN_getInstance())) {
      var tmp0_iterator = swiped.iterator_jk1svi_k$();
      while (tmp0_iterator.hasNext_bitz1p_k$()) {
        var c = tmp0_iterator.next_20eer_k$();
        this.turn_wou2r5_k$(c.dir_1, 'swipe');
      }
    }
    if ((this.game_1.state_1.equals(State_WAIT_getInstance()) ? true : this.game_1.looking_1) ? this.far_1 > 20.0 : false) {
      this.turn_wou2r5_k$(this.game_1.dir_1, 'swipe');
    }
    this.recognizer_1.ticked_c6qwug_k$(this.info_1);
    this.rest_1 = this.rest_1 + dt;
    $l$loop: while (true) {
      var tmp = this.rest_1;
      if (!(tmp >= 5)) {
        break $l$loop;
      }
      var tmp_0 = this;
      var tmp_1 = this.rest_1;
      tmp_0.rest_1 = tmp_1 - 5;
      this.game_1.tick_pmio1f_k$();
    }
    var tmp3_iterator = this.game_1.events_1.iterator_jk1svi_k$();
    while (tmp3_iterator.hasNext_bitz1p_k$()) {
      var e = tmp3_iterator.next_20eer_k$();
      this.scene_1.happened_hoadm6_k$(e);
      hear(e);
      if (e.kind_1 === 'up' ? true : e.kind_1 === 'look') {
        afresh(this);
      }
      switch (e.kind_1) {
        case 'fall':
        case 'swept':
        case 'lamp':
        case 'crown':
        case 'gateOpen':
        case 'bump':
        case 'button':
        case 'buttonUp':
        case 'passed':
        case 'hurt':
        case 'bank':
        case 'over':
        case 'sling':
        case 'gong':
        case 'cutRope':
        case 'sun':
        case 'lap':
        case 'felled':
          this.lab_1('{"k":"' + e.kind_1 + '","n":' + this.game_1.ticks_1 + ',"x":' + this.game_1.get_ox_kntnri_k$() + ',"y":' + this.game_1.get_oy_kntnrh_k$() + ',"notes":' + this.game_1.notes_1 + ',"score":' + this.game_1.score_1 + '}');
          break;
        case 'look':
          this.lab_1('{"k":"look","n":' + this.game_1.ticks_1 + ',"room":"' + e.tag_1 + '"}');
          break;
      }
    }
    this.game_1.events_1.clear_j9egeb_k$();
    this.scene_1.step_kg6zje_k$(dt / 1000);
    if (this.game_1.state_1.equals(State_WON_getInstance())) {
      this.end_laoys1_k$('won');
    }
    if (this.game_1.state_1.equals(State_OVER_getInstance())) {
      this.end_laoys1_k$('over');
    }
  };
  protoOf(JourneySession).turn_wou2r5_k$ = function (d, by) {
    this.told_1 = true;
    this.lab_1('{"k":"turn","n":' + this.game_1.ticks_1 + ',"d":' + d + ',"by":"' + by + '"}');
    this.game_1.turn_q7x579_k$(d);
  };
  protoOf(JourneySession).end_laoys1_k$ = function (why) {
    if (this.over_1)
      return Unit_instance;
    this.over_1 = true;
    var tmp = this.game_1.ticks_1;
    var tmp_0 = this.game_1.get_ox_kntnri_k$();
    var tmp_1 = this.game_1.get_oy_kntnrh_k$();
    var tmp_2 = this.game_1.notes_1;
    var tmp_3 = this.game_1.score_1;
    var tmp_4 = this.game_1.harpsTaken_1;
    var tmp_5 = this.game_1.hits_1;
    var tmp_6 = this.game_1.bumps_1;
    var tmp_7 = this.game_1.falls_1;
    var tmp_8 = this.game_1.playTicks_1;
    this.lab_1('{"k":"end","why":"' + why + '","n":' + tmp + ',"x":' + tmp_0 + ',"y":' + tmp_1 + ',"notes":' + tmp_2 + ',"score":' + tmp_3 + ',"harps":' + tmp_4 + ',"hits":' + tmp_5 + ',"bumps":' + tmp_6 + ',"falls":' + tmp_7 + ',"ms":' + imul(tmp_8, 5) + '}');
  };
  protoOf(JourneySession).forget_ohcu03_k$ = function () {
    this.recognizer_1 = new LearnedRecognizer(VOID, VOID, new Reading());
    this.inStroke_1 = false;
    this.span_1 = 0.0;
    this.far_1 = 0.0;
    this.tapUp_1 = new Long(-9999, -1);
  };
  protoOf(JourneySession).down_557bvy_k$ = function (t, x, y) {
    this.inStroke_1 = true;
    this.told_1 = false;
    this.t0__1 = t;
    this.n0__1 = this.game_1.ticks_1;
    this.x0__1 = x;
    this.y0__1 = y;
    this.span_1 = 0.0;
    this.fx_1 = x;
    this.fy_1 = y;
    this.far_1 = 0.0;
    this.lastT_1 = t;
    this.ptT_1 = t;
    this.pts_1.setLength_oy0ork_k$(0);
    point(this, t, x, y);
    this.recognizer_1.down_557bvy_k$(t, x, y);
  };
  protoOf(JourneySession).move_lizkjh_k$ = function (tIn, x, y) {
    if (!this.inStroke_1)
      return Unit_instance;
    // Inline function 'kotlin.comparisons.maxOf' call
    var b = this.lastT_1;
    var t = tIn.compareTo_222nlo_k$(b) >= 0 ? tIn : b;
    this.lastT_1 = t;
    point(this, t, x, y);
    var tmp0_iterator = this.recognizer_1.move_xj8g29_k$(t, x, y, this.info_1).iterator_jk1svi_k$();
    while (tmp0_iterator.hasNext_bitz1p_k$()) {
      var c = tmp0_iterator.next_20eer_k$();
      this.turn_wou2r5_k$(c.dir_1, 'swipe');
    }
    var d = this.game_1.get_intendedDir_cviupz_k$();
    if ((!this.told_1 ? !(d === this.game_1.dir_1) : false) ? (x - this.fx_1) * dx(d) + (y - this.fy_1) * dy(d) > 20.0 : false) {
      this.turn_wou2r5_k$(d, 'swipe');
    }
  };
  protoOf(JourneySession).up_a7bxqs_k$ = function (tIn, x, y, cancelled) {
    if (!this.inStroke_1)
      return Unit_instance;
    // Inline function 'kotlin.comparisons.maxOf' call
    var b = this.lastT_1;
    var t = tIn.compareTo_222nlo_k$(b) >= 0 ? tIn : b;
    this.inStroke_1 = false;
    if (!cancelled) {
      point(this, t, x, y);
      var tmp0_iterator = this.recognizer_1.up_xzzehx_k$(t, x, y, this.info_1).iterator_jk1svi_k$();
      while (tmp0_iterator.hasNext_bitz1p_k$()) {
        var c = tmp0_iterator.next_20eer_k$();
        this.turn_wou2r5_k$(c.dir_1, 'swipe');
      }
    }
    this.lab_1('{"k":"stroke","t":' + this.t0__1.toString() + ',"n":' + this.n0__1 + ',"n1":' + this.game_1.ticks_1 + ',"pts":"' + this.pts_1 + '"}');
    if ((cancelled ? true : t.minus_eruey4_k$(this.t0__1).compareTo_222nlo_k$(new Long(300, 0)) > 0) ? true : this.span_1 > 12.0) {
      this.tapUp_1 = new Long(-9999, -1);
      return Unit_instance;
    }
    var tmp;
    var containsArg = this.t0__1.minus_eruey4_k$(this.tapUp_1);
    if ((new Long(70, 0)).compareTo_222nlo_k$(containsArg) <= 0 ? containsArg.compareTo_222nlo_k$(new Long(300, 0)) <= 0 : false) {
      // Inline function 'kotlin.math.abs' call
      var x_0 = this.x0__1 - this.tapX_1;
      var tmp_0 = Math.abs(x_0);
      // Inline function 'kotlin.math.abs' call
      var x_1 = this.y0__1 - this.tapY_1;
      tmp = tmp_0 + Math.abs(x_1) <= 15.0;
    } else {
      tmp = false;
    }
    if (tmp) {
      this.marks_1 = this.marks_1 + 1 | 0;
      this.lab_1('{"k":"mark","n":' + this.n0__1 + ',"x":' + this.game_1.get_ox_kntnri_k$() + ',"y":' + this.game_1.get_oy_kntnrh_k$() + '}');
      var tmp3_safe_receiver = this.onMark_1;
      if (tmp3_safe_receiver == null)
        null;
      else
        tmp3_safe_receiver();
      this.tapUp_1 = new Long(-9999, -1);
    } else {
      this.tapUp_1 = t;
      this.tapX_1 = this.x0__1;
      this.tapY_1 = this.y0__1;
    }
  };
  function Input(at, dir, how) {
    this.at_1 = at;
    this.dir_1 = dir;
    this.how_1 = how;
  }
  function num($this, line, key) {
    return toInt(ensureNotNull(Regex_init_$Create$('"' + key + '":(-?[0-9]+)').find$default_xakyli_k$(line)).get_groupValues_rkv314_k$().get_c1px32_k$(1));
  }
  function settings($this, line) {
    var tmp = Companion_getInstance_22();
    var tmp0_safe_receiver = Regex_init_$Create$('"set":"([^"]*)"').find$default_xakyli_k$(line);
    var tmp1_safe_receiver = tmp0_safe_receiver == null ? null : tmp0_safe_receiver.get_groupValues_rkv314_k$();
    var tmp2_elvis_lhs = tmp1_safe_receiver == null ? null : tmp1_safe_receiver.get_c1px32_k$(1);
    return tmp.of_5gnbr7_k$(tmp2_elvis_lhs == null ? '' : tmp2_elvis_lhs);
  }
  function _init_$opt(run, this$0, key, def) {
    return contains_1(run, '"' + key + '":') ? num(this$0, run, key) : def;
  }
  function Replay(files, text, nth) {
    nth = nth === VOID ? 0 : nth;
    this.inputs_1 = ArrayList_init_$Create$();
    this.next_1 = 0;
    // Inline function 'kotlin.collections.filter' call
    // Inline function 'kotlin.collections.filterTo' call
    var this_0 = get_indices_0(text);
    var destination = ArrayList_init_$Create$();
    var tmp0_iterator = this_0.iterator_jk1svi_k$();
    while (tmp0_iterator.hasNext_bitz1p_k$()) {
      var element = tmp0_iterator.next_20eer_k$();
      // Inline function 'com.davidsnake.game.journey.Replay.<anonymous>' call
      if (contains_1(text.get_c1px32_k$(element), '"k":"run"')) {
        destination.add_utx5q5_k$(element);
      }
    }
    var starts = destination;
    var tmp = starts.get_c1px32_k$(nth);
    // Inline function 'kotlin.collections.getOrElse' call
    var index = nth + 1 | 0;
    var tmp_0;
    if (index >= 0 ? index <= get_lastIndex_1(starts) : false) {
      tmp_0 = starts.get_c1px32_k$(index);
    } else {
      // Inline function 'com.davidsnake.game.journey.Replay.<anonymous>' call
      tmp_0 = text.get_size_woubt6_k$();
    }
    var tmp$ret$4 = tmp_0;
    var log = text.subList_xle3r2_k$(tmp, tmp$ret$4);
    var run = first(log);
    var tmp_1 = this;
    var tmp_2 = Companion_instance_18.load_cwrmqs_k$(files);
    var tmp_3 = num(this, run, 'seed');
    Companion_getInstance_20();
    Companion_getInstance_20();
    tmp_1.game_1 = new JourneyGame(tmp_2, tmp_3, 33.0, 15.0);
    this.game_1.set_6wwil8_k$(settings(this, run));
    var tmp_4 = num(this, run, 'at');
    var tmp_5 = _init_$opt(run, this, 'notes', -1);
    var tmp_6 = _init_$opt(run, this, 'score', 0);
    // Inline function 'kotlin.collections.mapNotNull' call
    var tmp0_safe_receiver = Regex_init_$Create$('"taken":"([0-9.]*)"').find$default_xakyli_k$(run);
    var tmp1_safe_receiver = tmp0_safe_receiver == null ? null : tmp0_safe_receiver.get_groupValues_rkv314_k$();
    var tmp2_elvis_lhs = tmp1_safe_receiver == null ? null : tmp1_safe_receiver.get_c1px32_k$(1);
    // Inline function 'kotlin.collections.mapNotNullTo' call
    var this_1 = split(tmp2_elvis_lhs == null ? '' : tmp2_elvis_lhs, charArrayOf([_Char___init__impl__6a9atx(46)]));
    var destination_0 = ArrayList_init_$Create$();
    // Inline function 'kotlin.collections.forEach' call
    var tmp0_iterator_0 = this_1.iterator_jk1svi_k$();
    while (tmp0_iterator_0.hasNext_bitz1p_k$()) {
      var element_0 = tmp0_iterator_0.next_20eer_k$();
      // Inline function 'kotlin.collections.mapNotNullTo.<anonymous>' call
      // Inline function 'com.davidsnake.game.journey.Replay.<anonymous>' call
      var tmp0_safe_receiver_0 = toIntOrNull(element_0);
      if (tmp0_safe_receiver_0 == null)
        null;
      else {
        // Inline function 'kotlin.let' call
        // Inline function 'kotlin.contracts.contract' call
        destination_0.add_utx5q5_k$(tmp0_safe_receiver_0);
      }
    }
    this.game_1.begin_c7o8ip_k$(tmp_4, tmp_5, tmp_6, destination_0, _init_$opt(run, this, 'rests', 0) === 1);
    this.strange_1 = contains_1(run, '"zones":') ? !contains_1(run, '"zones":"' + Companion_instance_18.sum_c4ofgp_k$(files) + '"') : false;
    var last = 0;
    var tmp3_iterator = log.iterator_jk1svi_k$();
    while (tmp3_iterator.hasNext_bitz1p_k$()) {
      var l = tmp3_iterator.next_20eer_k$();
      if (contains_1(l, '"n":')) {
        // Inline function 'kotlin.comparisons.maxOf' call
        var a = last;
        var b = num(this, l, 'n');
        last = Math.max(a, b);
      }
      if (contains_1(l, '"k":"turn"')) {
        this.inputs_1.add_utx5q5_k$(new Input(num(this, l, 'n'), num(this, l, 'd'), null));
      }
      if (contains_1(l, '"k":"set"')) {
        this.inputs_1.add_utx5q5_k$(new Input(num(this, l, 'n'), -1, settings(this, l)));
      }
    }
    this.end_1 = last;
  }
  protoOf(Replay).tick_pmio1f_k$ = function () {
    while (this.next_1 < this.inputs_1.get_size_woubt6_k$() ? this.inputs_1.get_c1px32_k$(this.next_1).at_1 <= this.game_1.ticks_1 : false) {
      var tmp1 = this.next_1;
      this.next_1 = tmp1 + 1 | 0;
      var i = this.inputs_1.get_c1px32_k$(tmp1);
      if (!(i.how_1 == null)) {
        this.game_1.set_6wwil8_k$(i.how_1);
      } else {
        this.game_1.turn_q7x579_k$(i.dir_1);
      }
    }
    this.game_1.tick_pmio1f_k$();
  };
  function _init_$inside(this$0, this$1, x, y) {
    var tmp;
    var tmp_0;
    var containsLower = this$0.d_1.x0__1;
    if (x <= this$0.d_1.x1__1 ? containsLower <= x : false) {
      var containsLower_0 = this$0.d_1.y0__1;
      tmp_0 = y <= this$0.d_1.y1__1 ? containsLower_0 <= y : false;
    } else {
      tmp_0 = false;
    }
    if (tmp_0) {
      tmp = this$1.g_1.isPath_ypu627_k$(x, y);
    } else {
      tmp = false;
    }
    return tmp;
  }
  function Earlier(ticks, falls, harps) {
    ticks = ticks === VOID ? 0 : ticks;
    falls = falls === VOID ? 0 : falls;
    harps = harps === VOID ? 0 : harps;
    this.ticks_1 = ticks;
    this.falls_1 = falls;
    this.harps_1 = harps;
  }
  function Companion_21() {
    Companion_instance_21 = this;
    this.CELL_1 = 48;
    this.SLICE_1 = 20;
    this.BLUE_1 = -5846288;
    this.DARK_1 = -14413025;
    this.INK_1 = -14140326;
    this.TITLE_1 = 4.0;
    this.COLORS_1 = mapOf_0([to('red', -2081743), to('blue', -13669408), to('green', -13653937), to('yellow', -867840), to('purple', -6664240), to('orange', -1015776), to('teal', -14647168), to('white', -723724), to('gold', -10240)]);
    var tmp = this;
    // Inline function 'kotlin.intArrayOf' call
    tmp.WAVE_1 = new Int32Array([0, 1, 2, 1]);
    this.BIG_1 = 1.16;
    this.FRIEND_1 = 1.1;
    this.DUSK_1 = 0.66;
    this.FALL_1 = 110;
    this.SCORE_X_1 = 3.68;
    this.SCORE_Y_1 = 0.83;
    this.TOPPLE_1 = 110;
    this.JOIN_1 = 1.03;
  }
  protoOf(Companion_21).colorOf_guk6u8_k$ = function (name) {
    var tmp0_elvis_lhs = this.COLORS_1.get_wei43m_k$(name);
    return tmp0_elvis_lhs == null ? ensureNotNull(this.COLORS_1.get_wei43m_k$('white')) : tmp0_elvis_lhs;
  };
  protoOf(Companion_21).withAlpha_m188yu_k$ = function (c, a) {
    var tmp = c & 16777215;
    // Inline function 'kotlin.math.max' call
    // Inline function 'kotlin.math.min' call
    var b = Math.min(1.0, a);
    var tmp$ret$1 = Math.max(0.0, b);
    return tmp | numberToInt(tmp$ret$1 * 255) << 24;
  };
  var Companion_instance_21;
  function Companion_getInstance_21() {
    if (Companion_instance_21 == null)
      new Companion_21();
    return Companion_instance_21;
  }
  function Bit(x, y, vx, vy, born, life, sprite, color, size, grav, tx, ty, homing) {
    tx = tx === VOID ? 0.0 : tx;
    ty = ty === VOID ? 0.0 : ty;
    homing = homing === VOID ? false : homing;
    this.x_1 = x;
    this.y_1 = y;
    this.vx_1 = vx;
    this.vy_1 = vy;
    this.born_1 = born;
    this.life_1 = life;
    this.sprite_1 = sprite;
    this.color_1 = color;
    this.size_1 = size;
    this.grav_1 = grav;
    this.tx_1 = tx;
    this.ty_1 = ty;
    this.homing_1 = homing;
  }
  function Wave(x, y, color, born, life, from, to, width) {
    this.x_1 = x;
    this.y_1 = y;
    this.color_1 = color;
    this.born_1 = born;
    this.life_1 = life;
    this.from_1 = from;
    this.to_1 = to;
    this.width_1 = width;
  }
  function Flight(x0, y0, x1, y1, born, life, home) {
    this.x0__1 = x0;
    this.y0__1 = y0;
    this.x1__1 = x1;
    this.y1__1 = y1;
    this.born_1 = born;
    this.life_1 = life;
    this.home_1 = home;
  }
  function Wire(ch, pts) {
    this.ch_1 = ch;
    this.pts_1 = pts;
  }
  function Decor(sprite, x, y, frames, ms, sway, drift, spin, top, flip, phase, on, off, once, over, fall, shade, shadeX, shadeY, shy, sea) {
    this.sprite_1 = sprite;
    this.x_1 = x;
    this.y_1 = y;
    this.frames_1 = frames;
    this.ms_1 = ms;
    this.sway_1 = sway;
    this.drift_1 = drift;
    this.spin_1 = spin;
    this.top_1 = top;
    this.flip_1 = flip;
    this.phase_1 = phase;
    this.on_1 = on;
    this.off_1 = off;
    this.once_1 = once;
    this.over_1 = over;
    this.fall_1 = fall;
    this.shade_1 = shade;
    this.shadeX_1 = shadeX;
    this.shadeY_1 = shadeY;
    this.shy_1 = shy;
    this.sea_1 = sea;
  }
  function Shade($outer, d) {
    this.$this_1 = $outer;
    this.d_1 = d;
    this.mouths_1 = ArrayList_init_$Create$();
    this.x_1 = (this.d_1.x0__1 + this.d_1.x1__1 | 0) / 2.0;
    this.y_1 = (this.d_1.y0__1 + this.d_1.y1__1 | 0) / 2.0;
    var tmp = this;
    // Inline function 'kotlin.math.max' call
    var a = this.d_1.x1__1 - this.d_1.x0__1 | 0;
    var b = this.d_1.y1__1 - this.d_1.y0__1 | 0;
    tmp.r_1 = Math.max(a, b) / 2.0 + 1;
    var a_0 = ArrayList_init_$Create$();
    var edge = HashSet_init_$Create$();
    var inductionVariable = this.d_1.y0__1;
    var last = this.d_1.y1__1;
    if (inductionVariable <= last)
      do {
        var y = inductionVariable;
        inductionVariable = inductionVariable + 1 | 0;
        var x = this.d_1.x0__1;
        while (x <= this.d_1.x1__1) {
          var from = x;
          while (_init_$inside(this, this.$this_1, x, y)) {
            var tmp$ret$1;
            $l$block_0: {
              // Inline function 'kotlin.collections.any' call
              var this_0 = numberRangeToNumber(0, 3);
              var tmp_0;
              if (isInterface(this_0, Collection)) {
                tmp_0 = this_0.isEmpty_y1axqb_k$();
              } else {
                tmp_0 = false;
              }
              if (tmp_0) {
                tmp$ret$1 = false;
                break $l$block_0;
              }
              var tmp0_iterator = this_0.iterator_jk1svi_k$();
              while (tmp0_iterator.hasNext_bitz1p_k$()) {
                var element = tmp0_iterator.next_20eer_k$();
                // Inline function 'com.davidsnake.game.journey.Shade.<anonymous>' call
                if (this.$this_1.g_1.isPath_ypu627_k$(x + dx(element) | 0, y + dy(element) | 0) ? !_init_$inside(this, this.$this_1, x + dx(element) | 0, y + dy(element) | 0) : false) {
                  tmp$ret$1 = true;
                  break $l$block_0;
                }
              }
              tmp$ret$1 = false;
            }
            if (tmp$ret$1) {
              edge.add_utx5q5_k$(new Pair(x, y));
            }
            x = x + 1 | 0;
          }
          if (x > from) {
            a_0.add_utx5q5_k$(imul(from, 48) - 12 | 0);
            a_0.add_utx5q5_k$(imul(y, 48) - 12 | 0);
            a_0.add_utx5q5_k$(imul(x - from | 0, 48) + 24 | 0);
            a_0.add_utx5q5_k$(72.0);
          } else {
            x = x + 1 | 0;
          }
        }
      }
       while (!(y === last));
    this.cells_1 = toFloatArray(a_0);
    $l$loop: while (true) {
      // Inline function 'kotlin.collections.isNotEmpty' call
      if (!!edge.isEmpty_y1axqb_k$()) {
        break $l$loop;
      }
      var one = ArrayList_init_$Create$();
      var q = arrayListOf([first_0(edge)]);
      $l$loop_1: while (true) {
        // Inline function 'kotlin.collections.isNotEmpty' call
        if (!!q.isEmpty_y1axqb_k$()) {
          break $l$loop_1;
        }
        var c = q.removeAt_6niowx_k$(q.get_size_woubt6_k$() - 1 | 0);
        if (!edge.remove_cedx0m_k$(c))
          continue $l$loop_1;
        one.add_utx5q5_k$(c);
        var inductionVariable_0 = 0;
        if (inductionVariable_0 <= 3)
          do {
            var k = inductionVariable_0;
            inductionVariable_0 = inductionVariable_0 + 1 | 0;
            q.add_utx5q5_k$(new Pair(c.first_1 + dx(k) | 0, c.second_1 + dy(k) | 0));
          }
           while (inductionVariable_0 <= 3);
      }
      // Inline function 'kotlin.collections.map' call
      // Inline function 'kotlin.collections.mapTo' call
      var destination = ArrayList_init_$Create$_0(collectionSizeOrDefault(one, 10));
      var tmp0_iterator_0 = one.iterator_jk1svi_k$();
      while (tmp0_iterator_0.hasNext_bitz1p_k$()) {
        var item = tmp0_iterator_0.next_20eer_k$();
        // Inline function 'com.davidsnake.game.journey.Shade.<anonymous>' call
        var tmp$ret$5 = item.first_1;
        destination.add_utx5q5_k$(tmp$ret$5);
      }
      var tmp_1 = average_0(destination);
      // Inline function 'kotlin.collections.map' call
      // Inline function 'kotlin.collections.mapTo' call
      var destination_0 = ArrayList_init_$Create$_0(collectionSizeOrDefault(one, 10));
      var tmp0_iterator_1 = one.iterator_jk1svi_k$();
      while (tmp0_iterator_1.hasNext_bitz1p_k$()) {
        var item_0 = tmp0_iterator_1.next_20eer_k$();
        // Inline function 'com.davidsnake.game.journey.Shade.<anonymous>' call
        var tmp$ret$8 = item_0.second_1;
        destination_0.add_utx5q5_k$(tmp$ret$8);
      }
      this.mouths_1.add_utx5q5_k$(new Pair(tmp_1, average_0(destination_0)));
    }
  }
  function spray($this, x, y, n, sprite, color, speed, life, size, grav) {
    // Inline function 'kotlin.repeat' call
    // Inline function 'kotlin.contracts.contract' call
    var inductionVariable = 0;
    if (inductionVariable < n)
      do {
        var index = inductionVariable;
        inductionVariable = inductionVariable + 1 | 0;
        // Inline function 'com.davidsnake.game.journey.Scene.spray.<anonymous>' call
        var a = $this.rng_1.nextDouble_s2xvfg_k$() * 2 * get_PI();
        var v = speed * (0.4 + 0.6 * $this.rng_1.nextDouble_s2xvfg_k$());
        // Inline function 'kotlin.math.cos' call
        var tmp = Math.cos(a) * v;
        // Inline function 'kotlin.math.sin' call
        var tmp$ret$1 = Math.sin(a);
        $this.bits_1.add_utx5q5_k$(new Bit(x, y, tmp, tmp$ret$1 * v, $this.clock_1, life * (0.6 + 0.4 * $this.rng_1.nextDouble_s2xvfg_k$()), sprite, color, size, grav));
      }
       while (inductionVariable < n);
  }
  function spray$default($this, x, y, n, sprite, color, speed, life, size, grav, $super) {
    size = size === VOID ? sprite == null ? 5.0 : 1.0 : size;
    grav = grav === VOID ? 0.0 : grav;
    return spray($this, x, y, n, sprite, color, speed, life, size, grav);
  }
  function wave($this, x, y, color, life, from, to, width, late) {
    $this.waves_1.add_utx5q5_k$(new Wave(x, y, color, $this.clock_1 + late, life, from, to, width));
  }
  function wave$default($this, x, y, color, life, from, to, width, late, $super) {
    late = late === VOID ? 0.0 : late;
    return wave($this, x, y, color, life, from, to, width, late);
  }
  function seen($this, x, y, r) {
    return ((x > $this.l_1 - r ? x < $this.l_1 + $this.g_1.viewW_1 + r : false) ? y > $this.t_1 - r : false) ? y < $this.t_1 + $this.g_1.viewH_1 + r : false;
  }
  function seen$default($this, x, y, r, $super) {
    r = r === VOID ? 1.0 : r;
    return seen($this, x, y, r);
  }
  function px($this, c) {
    return (c + 0.5) * 48;
  }
  function Caption(en, from, he, fromHe, at) {
    this.en_1 = en;
    this.from_1 = from;
    this.he_1 = he;
    this.fromHe_1 = fromHe;
    this.at_1 = at;
  }
  function placeFor($this, a) {
    var x0 = $this.g_1.camera_1.goalX_1 + 0.5;
    var y0 = $this.g_1.camera_1.goalY_1 + 0.5;
    // Inline function 'kotlin.math.max' call
    var a_0 = ($this.hebrew_1 ? a.he_1 : a.en_1).length * 0.27;
    var b = ($this.hebrew_1 ? a.fromHe_1 : a.from_1).length * 0.15;
    var half = Math.max(a_0, b) + 0.4;
    var best = new Pair(0.5, 0.0);
    var least = 1.0E9;
    var w = $this.g_1.viewW_1;
    var inductionVariable = 0;
    if (inductionVariable <= 1)
      $l$loop: do {
        var low = inductionVariable;
        inductionVariable = inductionVariable + 1 | 0;
        if (low === 1 ? $this.looks_1 <= 2 : false)
          continue $l$loop;
        var mx = half + (low === 0 ? 8.4 : 0.3);
        while (mx <= w - half - (low === 0 ? 4.4 : 0.3)) {
          var tmp = placeFor$hidden(y0, x0, half, $this, mx, low === 0 ? 0.0 : $this.g_1.viewH_1 - 2.1);
          // Inline function 'kotlin.math.abs' call
          var x = mx - w / 2;
          var n = tmp + Math.abs(x) * 0.12 + low * 2.0;
          if (n < least - 1.0E-6) {
            least = n;
            best = new Pair(mx / w, low === 0 ? 0.0 : 1 - 2.1 / $this.g_1.viewH_1);
          }
          mx = mx + 0.5;
        }
      }
       while (inductionVariable <= 1);
    return best;
  }
  function drawCaption($this, c, width, height) {
    var tmp$ret$0;
    $l$block_0: {
      // Inline function 'kotlin.collections.any' call
      var this_0 = $this.g_1.towers_1;
      var tmp;
      if (isInterface(this_0, Collection)) {
        tmp = this_0.isEmpty_y1axqb_k$();
      } else {
        tmp = false;
      }
      if (tmp) {
        tmp$ret$0 = false;
        break $l$block_0;
      }
      var tmp0_iterator = this_0.iterator_jk1svi_k$();
      while (tmp0_iterator.hasNext_bitz1p_k$()) {
        var element = tmp0_iterator.next_20eer_k$();
        // Inline function 'com.davidsnake.game.journey.Scene.drawCaption.<anonymous>' call
        if (((element.dir_1 === get_DOWN() ? element.get_py_kntnqm_k$() < $this.t_1 + 2 : false) ? element.get_px_kntnqn_k$() > $this.l_1 : false) ? element.get_px_kntnqn_k$() < $this.l_1 + $this.g_1.viewW_1 : false) {
          tmp$ret$0 = true;
          break $l$block_0;
        }
      }
      tmp$ret$0 = false;
    }
    var king = tmp$ret$0;
    if ($this.g_1.looking_1 ? !(king ? $this.clock_1 - $this.captionAt_1 > 2.5 : false) : false)
      $this.captionEnd_1 = $this.clock_1 + (king ? 0.5 : 4.0);
    var left = $this.captionEnd_1 - $this.clock_1;
    if (left <= 0.0 ? !$this.g_1.looking_1 : false)
      return Unit_instance;
    // Inline function 'kotlin.math.min' call
    var b = ($this.clock_1 - $this.captionAt_1) / 0.3;
    var here = Math.min(1.0, b);
    // Inline function 'kotlin.math.min' call
    var b_0 = left / 0.5;
    var k = Math.min(here, b_0);
    var a = $this.caption_1;
    if (!(a == null) ? k > 0.0 : false) {
      var cell = height / $this.g_1.viewH_1;
      // Inline function 'kotlin.math.max' call
      var a_0 = ($this.hebrew_1 ? a.he_1 : a.en_1).length * 0.27;
      var b_1 = ($this.hebrew_1 ? a.fromHe_1 : a.from_1).length * 0.15;
      var half = Math.max(a_0, b_1) * cell;
      var tmp1_elvis_lhs = $this.titlePlace_1;
      var tmp_0;
      if (tmp1_elvis_lhs == null) {
        // Inline function 'kotlin.also' call
        var tmp0_elvis_lhs = a.at_1;
        var this_1 = tmp0_elvis_lhs == null ? placeFor($this, a) : tmp0_elvis_lhs;
        // Inline function 'kotlin.contracts.contract' call
        // Inline function 'com.davidsnake.game.journey.Scene.drawCaption.<anonymous>' call
        $this.titlePlace_1 = this_1;
        tmp_0 = this_1;
      } else {
        tmp_0 = tmp1_elvis_lhs;
      }
      var tmp2_container = tmp_0;
      var x = tmp2_container.component1_7eebsc_k$();
      var y = tmp2_container.component2_7eebsb_k$();
      c.line_9t8458_k$(width * x - half + 0.6 * cell, height * (y + 0.067), width * x + half - 0.6 * cell, height * (y + 0.067), 1.84 * cell, Companion_getInstance_21().withAlpha_m188yu_k$(1054760, 0.36 * k));
      outlined($this, c, $this.hebrew_1 ? a.he_1 : a.en_1, width * x, height * (y + 0.066), height * 0.066, -1, k, 0);
      outlined($this, c, $this.hebrew_1 ? a.fromHe_1 : a.from_1, width * x, height * (y + 0.112), height * 0.036, -7558, k, 0);
    }
    if (!$this.g_1.looking_1)
      return Unit_instance;
    var u = height / ($this.g_1.viewH_1 * 48);
    var x_0 = ($this.g_1.headX_1 - $this.l_1) * 48 * u;
    var y_0 = ($this.g_1.headY_1 - $this.t_1) * 48 * u;
    var inductionVariable = 0;
    if (inductionVariable <= 2)
      do {
        var i = inductionVariable;
        inductionVariable = inductionVariable + 1 | 0;
        // Inline function 'kotlin.math.max' call
        // Inline function 'kotlin.math.sin' call
        var x_1 = $this.clock_1 * 5 - i * 0.9;
        var b_2 = Math.sin(x_1);
        var on = 0.35 + 0.65 * Math.max(0.0, b_2);
        var s = (1.25 + 0.62 * i) * 48 * u;
        var r = 12.48 * u;
        c.save_fbe7h_k$();
        c.move_erq98h_k$(x_0, y_0);
        c.turn_l73chh_k$($this.g_1.dir_1 * 90.0);
        var inductionVariable_0 = 0;
        if (inductionVariable_0 <= 1)
          do {
            var pass = inductionVariable_0;
            inductionVariable_0 = inductionVariable_0 + 1 | 0;
            // Inline function 'kotlin.intArrayOf' call
            var indexedObject = new Int32Array([-1, 1]);
            var inductionVariable_1 = 0;
            var last = indexedObject.length;
            while (inductionVariable_1 < last) {
              var side = indexedObject[inductionVariable_1];
              inductionVariable_1 = inductionVariable_1 + 1 | 0;
              c.line_9t8458_k$(side * r, -s + r, 0.0, -s, (pass === 0 ? 11.0 : 6.0) * u, Companion_getInstance_21().withAlpha_m188yu_k$(pass === 0 ? -14140326 : 16777215, on * here));
            }
          }
           while (inductionVariable_0 <= 1);
        c.restore_a1ykhu_k$();
      }
       while (inductionVariable <= 2);
    if ($this.looks_1 <= 2 ? $this.g_1.lookFor_1 > 250 : false) {
      var s_0 = $this.hebrew_1 ? '\u05D4\u05DB\u05D5\u05DC \u05DE\u05D7\u05DB\u05D4 \u05DC\u05DA: \u05D4\u05D7\u05DC\u05D9\u05E7\u05D5 \u05DB\u05D3\u05D9 \u05DC\u05D4\u05DE\u05E9\u05D9\u05DA' : 'Everything waits for you. Swipe to go on';
      var tmp_1;
      var tmp6_safe_receiver = $this.titlePlace_1;
      var tmp7_elvis_lhs = tmp6_safe_receiver == null ? null : tmp6_safe_receiver.second_1;
      if ((tmp7_elvis_lhs == null ? 0.0 : tmp7_elvis_lhs) <= 0.5) {
        tmp_1 = 0.955;
      } else {
        if (king) {
          tmp_1 = 0.83;
        } else {
          tmp_1 = 0.075;
        }
      }
      var y_1 = height * tmp_1;
      // Inline function 'kotlin.math.min' call
      var b_3 = ($this.g_1.lookFor_1 - 250 | 0) / 80.0;
      var k_0 = Math.min(1.0, b_3);
      var half_0 = s_0.length * 0.0108 * height;
      c.line_9t8458_k$(width / 2 - half_0, y_1 - 0.016 * height, width / 2 + half_0, y_1 - 0.016 * height, 0.07 * height, Companion_getInstance_21().withAlpha_m188yu_k$(1054760, 0.4 * k_0));
      outlined($this, c, s_0, width / 2, y_1, height * 0.045, -1, k_0, 0);
    }
  }
  function drawCount($this, c, height) {
    var u = height / 726.0;
    var v = $this.countNow_1;
    var tmp = $this.g_1.now_1 - $this.g_1.grewAt_1 | 0;
    var since = imul(tmp, 5) / 1000.0;
    // Inline function 'kotlin.math.max' call
    var b = 1 - since / 0.25;
    var pop = 1 + 0.35 * Math.max(0.0, b);
    // Inline function 'kotlin.math.max' call
    var b_0 = $this.g_1.score_1;
    var tmp$ret$1 = Math.max(0, b_0);
    var wide = 214 + imul(21, ('' + tmp$ret$1).length) | 0;
    c.line_9t8458_k$(44 * u, 40 * u, (wide - 22 | 0) * u, 40 * u, 72 * u, Companion_getInstance_21().withAlpha_m188yu_k$(1054760, 0.42 * v));
    // Inline function 'kotlin.math.min' call
    var tmp_0 = $this.g_1.notes_1;
    // Inline function 'kotlin.math.max' call
    var b_1 = $this.g_1.how_1.get_6bo4tg_k$('bank');
    var b_2 = tmp_0 / Math.max(1.0, b_1);
    var full = Math.min(1.0, b_2);
    c.ring_nb459k_k$(44 * u, 40 * u, 33 * u, 7 * u, Companion_getInstance_21().withAlpha_m188yu_k$(1054760, 0.31 * v));
    if (full > 0.0) {
      c.arc_5txd9y_k$(44 * u, 40 * u, 33 * u, 5 * u, 0.0, 360 * full, Companion_getInstance_21().withAlpha_m188yu_k$(16764960, v));
    }
    drawCount$icon(c, u, v, 'note_count', 44.0, 0.84 * pop);
    outlined($this, c, '' + $this.g_1.notes_1, 86 * u, 53 * u, 38 * u, -1, v, -1);
    var tmp$ret$4;
    $l$block: {
      // Inline function 'kotlin.collections.count' call
      var this_0 = $this.flights_1;
      var tmp_1;
      if (isInterface(this_0, Collection)) {
        tmp_1 = this_0.isEmpty_y1axqb_k$();
      } else {
        tmp_1 = false;
      }
      if (tmp_1) {
        tmp$ret$4 = 0;
        break $l$block;
      }
      var count = 0;
      var tmp0_iterator = this_0.iterator_jk1svi_k$();
      while (tmp0_iterator.hasNext_bitz1p_k$()) {
        var element = tmp0_iterator.next_20eer_k$();
        // Inline function 'com.davidsnake.game.journey.Scene.drawCount.<anonymous>' call
        if (element.home_1) {
          count = count + 1 | 0;
          checkCountOverflow(count);
        }
      }
      tmp$ret$4 = count;
    }
    var coming = tmp$ret$4;
    // Inline function 'kotlin.math.max' call
    var b_3 = 1 - ($this.clock_1 - $this.goldAt_1) / 0.2;
    var tmp$ret$6 = Math.max(0.0, b_3);
    drawCount$icon(c, u, v, 'score_count', 178.0, 0.84 * (1 + 0.45 * tmp$ret$6));
    // Inline function 'kotlin.math.max' call
    var b_4 = $this.g_1.score_1 - coming | 0;
    var tmp$ret$7 = Math.max(0, b_4);
    outlined($this, c, '' + tmp$ret$7, 206 * u, 53 * u, 38 * u, -7558, v, -1);
  }
  function drawFlights($this, c) {
    var tmp0_iterator = $this.flights_1.iterator_jk1svi_k$();
    $l$loop: while (tmp0_iterator.hasNext_bitz1p_k$()) {
      var f = tmp0_iterator.next_20eer_k$();
      var k = ($this.clock_1 - f.born_1) / f.life_1;
      if (!(0.0 <= k ? k <= 1.0 : false)) {
        if (k < 0.0 ? f.home_1 : false) {
          turned$default($this, c, 'note0', $this.l_1 + f.x0__1, $this.t_1 + f.y0__1, 0.0);
        }
        continue $l$loop;
      }
      var e = k * k * (3 - 2 * k);
      var x = $this.l_1 + f.x0__1 + (f.x1__1 - f.x0__1) * e;
      var tmp = $this.t_1 + f.y0__1 + (f.y1__1 - f.y0__1) * e;
      // Inline function 'kotlin.math.sin' call
      var x_0 = k * get_PI();
      var y = tmp - Math.sin(x_0) * 1.6;
      var gold = f.home_1 ? k > 0.45 : k < 0.55;
      turned($this, c, gold ? 'note_gold' : 'note0', x, y, 360 * k, 1.0 - 0.25 * (f.home_1 ? k : 1 - k));
    }
  }
  function outlined($this, c, s, x, y, size, color, a, align) {
    // Inline function 'kotlin.math.max' call
    var b = size * 0.055;
    var o = Math.max(1.5, b);
    var inductionVariable = 0;
    if (inductionVariable < 8)
      do {
        var k = inductionVariable;
        inductionVariable = inductionVariable + 1 | 0;
        // Inline function 'kotlin.math.cos' call
        var x_0 = k * get_PI() / 4;
        var tmp = x + o * Math.cos(x_0);
        // Inline function 'kotlin.math.sin' call
        var x_1 = k * get_PI() / 4;
        var tmp$ret$2 = Math.sin(x_1);
        c.text_ueigit_k$(s, tmp, y + o * tmp$ret$2, size, Companion_getInstance_21().withAlpha_m188yu_k$(1054760, a * a * a), align);
      }
       while (inductionVariable < 8);
    c.text_ueigit_k$(s, x, y, size, Companion_getInstance_21().withAlpha_m188yu_k$(color, a), align);
  }
  function drawEnd($this, c, width, height) {
    var tmp = $this.g_1.now_1 - $this.g_1.wonAt_1 | 0;
    var a = imul(tmp, 5) / 1000.0 - 1.6;
    if (a < 0.0)
      return Unit_instance;
    // Inline function 'kotlin.math.min' call
    var b = a / 0.6;
    var k = Math.min(1.0, b);
    var size = height * 0.1;
    var x = width * coerceIn(($this.g_1.crownX_1 + 8.3 - $this.g_1.camera_1.left_7c74x_k$(1.0)) / $this.g_1.viewW_1, 0.2, 0.8);
    var y = height * coerceIn(($this.g_1.crownY_1 + 4.6 - $this.g_1.camera_1.top_ar4hin_k$(1.0)) / $this.g_1.viewH_1, 0.2, 0.86);
    var tmp_0 = $this.earlier_1.ticks_1 + $this.g_1.playTicks_1 | 0;
    var s = imul(tmp_0, 5) / 1000 | 0;
    var time = '' + (s / 60 | 0) + ':' + padStart((s % 60 | 0).toString(), 2, _Char___init__impl__6a9atx(48));
    outlined($this, c, $this.hebrew_1 ? '\u05D3\u05D5\u05D3 \u05D4\u05DE\u05DC\u05DA!' : 'King David!', x, y, size, -10240, k, 0);
    var n = $this.g_1.score_1 + $this.g_1.notes_1 | 0;
    outlined($this, c, $this.hebrew_1 ? '' + n + ' \u05DE\u05EA\u05D5\u05DA ' + $this.harpsInAll_1 + ' \u05EA\u05D5\u05D5\u05D9\u05DD   ' + time + '   \u05E0\u05E4\u05D9\u05DC\u05D5\u05EA: ' + ($this.earlier_1.falls_1 + $this.g_1.falls_1 | 0) : '' + n + ' of ' + $this.harpsInAll_1 + ' notes   ' + time + '   falls: ' + ($this.earlier_1.falls_1 + $this.g_1.falls_1 | 0), x, y + height * 0.09, size * 0.5, -1, k, 0);
  }
  function drawOver($this, c, width, height) {
    var tmp = $this.g_1.now_1 - $this.g_1.overAt_1 | 0;
    var a = imul(tmp, 5) / 1000.0;
    // Inline function 'kotlin.math.min' call
    var b = a / 0.4;
    var k = Math.min(1.0, b);
    var x = ($this.g_1.headX_1 - $this.l_1) / $this.g_1.viewW_1 * width;
    var y = ($this.g_1.headY_1 - $this.t_1) / $this.g_1.viewH_1 * height;
    c.night$default_x0gdbm_k$(x, y, height * 0.17 * k, 1.0);
    var ty = y > height * 0.55 ? height * 0.3 : height * 0.72;
    outlined($this, c, $this.hebrew_1 ? '\u05D4\u05DE\u05E9\u05D7\u05E7 \u05E0\u05D2\u05DE\u05E8' : 'Game over', width / 2, ty, height * 0.12, -1, k, 0);
    var tmp_0 = $this.earlier_1.ticks_1 + $this.g_1.playTicks_1 | 0;
    var s = imul(tmp_0, 5) / 1000 | 0;
    var time = '' + (s / 60 | 0) + ':' + padStart((s % 60 | 0).toString(), 2, _Char___init__impl__6a9atx(48));
    // Inline function 'kotlin.let' call
    var tmp0_safe_receiver = $this.g_1.get_lamp_wopoo1_k$();
    var tmp1_elvis_lhs = tmp0_safe_receiver == null ? null : tmp0_safe_receiver.x_1;
    // Inline function 'kotlin.contracts.contract' call
    // Inline function 'com.davidsnake.game.journey.Scene.drawOver.<anonymous>' call
    var it = $this.g_1.map_1.zoneAt_6l0jg9_k$(tmp1_elvis_lhs == null ? $this.g_1.get_ox_kntnri_k$() : tmp1_elvis_lhs);
    var far = $this.hebrew_1 ? it.titleHe_1 : it.titleEn_1;
    outlined($this, c, $this.hebrew_1 ? far + '   \u05E0\u05D1\u05DC\u05D9\u05DD: ' + ($this.earlier_1.harps_1 + $this.g_1.harpsTaken_1 | 0) + '   ' + time : far + '   harps: ' + ($this.earlier_1.harps_1 + $this.g_1.harpsTaken_1 | 0) + '   ' + time, width / 2, ty + height * 0.09, height * 0.05, -7558, k, 0);
    // Inline function 'kotlin.math.max' call
    // Inline function 'kotlin.math.min' call
    var b_0 = (a - 1.2) / 0.4;
    var b_1 = Math.min(1.0, b_0);
    var tmp_1 = Math.max(0.0, b_1);
    // Inline function 'kotlin.math.sin' call
    var x_0 = $this.clock_1 * 4;
    var b_2 = tmp_1 * (0.75 + 0.25 * Math.sin(x_0));
    outlined($this, c, $this.hebrew_1 ? '\u05E0\u05D2\u05D9\u05E2\u05D4: \u05DE\u05D4\u05EA\u05D7\u05DC\u05D4' : 'Tap to start again', width / 2, ty + height * 0.18, height * 0.045, -1, b_2, 0);
  }
  function lerp_0($this, a, b, f) {
    return a + (b - a) * f;
  }
  function turned($this, c, sprite, x, y, deg, size) {
    c.save_fbe7h_k$();
    c.move_erq98h_k$(px($this, x), px($this, y));
    if (!(deg === 0.0)) {
      c.turn_l73chh_k$(deg);
    }
    if (!(size === 1.0)) {
      c.scale_ba85bu_k$(size, size);
    }
    c.sprite_gv0sud_k$(sprite, 0.0, 0.0);
    c.restore_a1ykhu_k$();
  }
  function turned$default($this, c, sprite, x, y, deg, size, $super) {
    size = size === VOID ? 1.0 : size;
    return turned($this, c, sprite, x, y, deg, size);
  }
  function frame($this, ms, shift) {
    return Companion_getInstance_21().WAVE_1[(numberToInt($this.clock_1 * 1000 / ms) + shift | 0) & 3];
  }
  function drawDavid($this, c, f, near) {
    var s = lerp_0($this, $this.g_1.prevBodyS_1, $this.g_1.bodyS_1, f);
    var tmp = $this.g_1.now_1 - $this.g_1.grewAt_1 | 0;
    var sinceHarp = imul(tmp, 5) / 1000.0;
    var inductionVariable = $this.g_1.notes_1 - 1 | 0;
    if (0 <= inductionVariable)
      $l$loop: do {
        var i = inductionVariable;
        inductionVariable = inductionVariable + -1 | 0;
        $this.g_1.wayPoint_khzyg2_k$(s - (i + 1 | 0), $this.p_1);
        if (($this.p_1[2] <= 0.0 ? true : !seen$default($this, $this.p_1[0], $this.p_1[1])) ? true : $this.g_1.distance_jqckuj_k$($this.p_1[0], $this.p_1[1]) > near)
          continue $l$loop;
        // Inline function 'kotlin.math.max' call
        // Inline function 'kotlin.math.abs' call
        var x = sinceHarp * 22 - i;
        var b = 1 - Math.abs(x) / 1.6;
        var wave = 1 + 0.35 * Math.max(0.0, b);
        var tmp_0;
        var tmp_1;
        if (i === $this.g_1.knot_1) {
          var containsArg = $this.g_1.now_1 - $this.g_1.knotAt_1 | 0;
          tmp_1 = 0 <= containsArg ? containsArg <= 90 : false;
        } else {
          tmp_1 = false;
        }
        if (tmp_1) {
          tmp_0 = 1 - ($this.g_1.now_1 - $this.g_1.knotAt_1 | 0) / 90.0;
        } else {
          tmp_0 = 0.0;
        }
        var no = tmp_0;
        if (no > 0.0) {
          c.ring_nb459k_k$(px($this, $this.p_1[0]), px($this, $this.p_1[1]), 24 + 9 * (1 - no), 5.0, Companion_getInstance_21().withAlpha_m188yu_k$(14695473, no));
        }
        var tmp_2 = 'note' + frame($this, 110, i);
        var tmp_3 = $this.p_1[0];
        var tmp_4 = $this.p_1[1];
        // Inline function 'kotlin.math.sin' call
        var x_0 = $this.clock_1 * 5 + i * 0.7;
        var tmp_5 = Math.sin(x_0) * 5;
        // Inline function 'kotlin.math.sin' call
        var x_1 = ($this.g_1.now_1 - $this.g_1.knotAt_1 | 0) * 0.45;
        var tmp$ret$3 = Math.sin(x_1);
        turned($this, c, tmp_2, tmp_3, tmp_4, tmp_5 + tmp$ret$3 * 24 * no, $this.p_1[2] * wave * (1 + 0.3 * no));
      }
       while (0 <= inductionVariable);
    var x_2 = {_v: lerp_0($this, $this.g_1.prevHeadX_1, $this.g_1.headX_1, f)};
    var y = {_v: lerp_0($this, $this.g_1.prevHeadY_1, $this.g_1.headY_1, f)};
    var tmp1_safe_receiver = $this.g_1.seat_1;
    if (tmp1_safe_receiver == null)
      null;
    else {
      // Inline function 'kotlin.let' call
      // Inline function 'kotlin.contracts.contract' call
      var sx = tmp1_safe_receiver.component1_7eebsc_k$();
      var sy = tmp1_safe_receiver.component2_7eebsb_k$();
      var tmp_6;
      if ($this.g_1.state_1.equals(State_WON_getInstance())) {
        // Inline function 'kotlin.let' call
        var tmp_7 = $this.g_1.now_1 - $this.g_1.wonAt_1 | 0;
        // Inline function 'kotlin.contracts.contract' call
        var k = coerceIn((imul(tmp_7, 5) / 1000.0 - 1.5) / 1.1, 0.0, 1.0);
        var e = k * k * (3 - 2 * k);
        x_2._v = x_2._v + (sx - x_2._v) * e;
        var tmp_8 = y._v;
        var tmp_9 = (sy - y._v) * e;
        // Inline function 'kotlin.math.sin' call
        var x_3 = k * get_PI();
        y._v = tmp_8 + (tmp_9 - 0.5 * Math.sin(x_3));
        tmp_6 = Unit_instance;
      }
    }
    var tmp_10;
    if ($this.g_1.looking_1) {
      var tmp_11 = $this.g_1.lookFor_1 - 130 | 0;
      tmp_10 = imul(tmp_11, 5) / 1000.0;
    } else {
      var tmp_12 = $this.g_1.now_1;
      // Inline function 'kotlin.math.max' call
      var b_0 = $this.g_1.upAt_1;
      var tmp_13 = tmp_12 - Math.max(0, b_0) | 0;
      tmp_10 = imul(tmp_13, 5) / 1000.0 - 0.9;
    }
    var waits = tmp_10;
    if (($this.g_1.state_1.equals(State_WAIT_getInstance()) ? true : $this.g_1.looking_1) ? waits > 0.0 : false) {
      // Inline function 'kotlin.let' call
      // Inline function 'kotlin.contracts.contract' call
      var k_0 = waits / 1.5 % 1.0;
      c.ring_nb459k_k$(px($this, x_2._v), px($this, y._v), 30 + 46 * k_0, 7 - 4 * k_0, Companion_getInstance_21().withAlpha_m188yu_k$(-14140326, 0.45 * (1 - k_0)));
      c.ring_nb459k_k$(px($this, x_2._v), px($this, y._v), 30 + 46 * k_0, 4 - 2.5 * k_0, Companion_getInstance_21().withAlpha_m188yu_k$(16777215, 0.95 * (1 - k_0)));
    }
    var wear = $this.g_1.map_1.zoneAt_6l0jg9_k$($this.g_1.get_ox_kntnri_k$()).wear_1;
    switch ($this.g_1.state_1.ordinal_1) {
      case 4:
        drawDavid$lies(wear, $this, c, x_2, y, $this.g_1.headAng_1 + 180, 0.65);
        break;
      case 2:
        var tmp_14 = $this.g_1.now_1 - $this.g_1.fellAt_1 | 0;
        var a = imul(tmp_14, 5) / 1000.0;
        // Inline function 'kotlin.math.min' call

        var b_1 = a / 0.5;
        var k_1 = Math.min(1.0, b_1);
        drawDavid$lies(wear, $this, c, x_2, y, $this.g_1.headAng_1 + 540 * k_1 * (2 - k_1), 1 - 0.35 * k_1);
        break;
      default:
        if (($this.g_1.get_safe_wou5ee_k$() ? !$this.g_1.get_held_won7ni_k$() : false) ? (($this.g_1.now_1 / 14 | 0) & 1) === 0 : false) {
          c.alpha_laayra_k$(0.35);
        }

        var a_0 = $this.g_1.prevHeadAng_1;
        a_0 = a_0 + ($this.g_1.headAng_1 - a_0) * f;
        var tmp_15;
        if ($this.g_1.state_1.equals(State_WON_getInstance())) {
          var tmp_16 = $this.g_1.now_1 - $this.g_1.wonAt_1 | 0;
          tmp_15 = imul(tmp_16, 5) / 1000.0;
        } else {
          tmp_15 = 0.0;
        }

        var won = tmp_15;
        // Inline function 'kotlin.let' call

        // Inline function 'kotlin.math.max' call

        // Inline function 'kotlin.math.min' call

        var b_2 = (won - 0.7) / 0.35;
        var b_3 = Math.min(1.0, b_2);
        // Inline function 'kotlin.contracts.contract' call

        // Inline function 'com.davidsnake.game.journey.Scene.drawDavid.<anonymous>' call

        // Inline function 'kotlin.math.sin' call

        var x_4 = Math.max(0.0, b_3) * 2.2;
        var tmp_17 = 0.9 * Math.sin(x_4);
        // Inline function 'kotlin.math.sin' call

        var great = 1 + tmp_17 / Math.sin(2.2);
        // Inline function 'kotlin.math.min' call

        var b_4 = won / 0.7;
        var w = Math.min(1.0, b_4);
        if (won > 0.0)
          a_0 = a_0 + (((180 - a_0) % 360 + 540) % 360 - 180) * w;
        if (!(wear === '') ? won <= 0.0 : false) {
          turned($this, c, wear, x_2._v, y._v, a_0, $this.g_1.portalSize_7v8jyl_k$(x_2._v, y._v) * 1.16);
        }

        drawDavid$him($this, c, x_2, y, a_0, $this.g_1.portalSize_7v8jyl_k$(x_2._v, y._v) * great);
        c.alpha_laayra_k$(1.0);
        if (won > 0.0) {
          var tmp_18 = x_2._v;
          var tmp_19 = y._v - 0.44 * great * w;
          // Inline function 'kotlin.math.sin' call
          var x_5 = w * get_PI();
          var tmp$ret$17 = Math.sin(x_5);
          turned($this, c, 'crown', tmp_18, tmp_19 - 1.6 * tmp$ret$17, (1 - w) * 360, (1.25 - 0.85 * w) * great);
        }

        break;
    }
  }
  function drawDavid$default($this, c, f, near, $super) {
    near = near === VOID ? 99.0 : near;
    return drawDavid($this, c, f, near);
  }
  function drawHarp($this, c, h, alpha) {
    if (!seen$default($this, h.x_1, h.y_1))
      return Unit_instance;
    c.alpha_laayra_k$(alpha);
    var tmp = 'harp' + frame($this, 110, h.x_1 + h.y_1 | 0);
    var tmp_0 = px($this, h.x_1);
    var tmp_1 = px($this, h.y_1);
    // Inline function 'kotlin.math.sin' call
    var x = $this.clock_1 * 3 + h.x_1;
    var tmp$ret$0 = Math.sin(x);
    c.sprite_gv0sud_k$(tmp, tmp_0, tmp_1 + tmp$ret$0 * 2);
    c.alpha_laayra_k$(1.0);
  }
  function drawHarp$default($this, c, h, alpha, $super) {
    alpha = alpha === VOID ? 1.0 : alpha;
    return drawHarp($this, c, h, alpha);
  }
  function drawSun($this, c, a) {
    var x = a.get_midX_woqhcp_k$();
    var y = a.get_midY_woqhcq_k$();
    if (!seen($this, x, y, 3.0))
      return Unit_instance;
    var on = $this.g_1.get_stopped_twbk0s_k$() ? ($this.g_1.now_1 - a.onAt_1 | 0) < a.hold_1 : false;
    // Inline function 'kotlin.math.max' call
    var a_0 = a.x1__1 - a.x_1 | 0;
    var b = a.y1__1 - a.y_1 | 0;
    var big = 1 + 0.75 * Math.max(a_0, b);
    if (on) {
      var inductionVariable = 0;
      if (inductionVariable <= 1)
        do {
          var pass = inductionVariable;
          inductionVariable = inductionVariable + 1 | 0;
          var inductionVariable_0 = 0;
          if (inductionVariable_0 < 16)
            do {
              var i = inductionVariable_0;
              inductionVariable_0 = inductionVariable_0 + 1 | 0;
              var a_1 = i * get_PI() / 8 + $this.clock_1 * 0.5;
              var r0 = 24 * big;
              var tmp = ((i % 2 | 0) === 0 ? 47 : 38) * big;
              // Inline function 'kotlin.math.sin' call
              var x_0 = $this.clock_1 * 5 + i * get_PI();
              var r1 = tmp * (1 + 0.06 * Math.sin(x_0));
              var tmp_0 = px($this, x);
              // Inline function 'kotlin.math.cos' call
              var tmp_1 = tmp_0 + Math.cos(a_1) * r0;
              var tmp_2 = px($this, y);
              // Inline function 'kotlin.math.sin' call
              var tmp_3 = tmp_2 + Math.sin(a_1) * r0;
              var tmp_4 = px($this, x);
              // Inline function 'kotlin.math.cos' call
              var tmp_5 = tmp_4 + Math.cos(a_1) * r1;
              var tmp_6 = px($this, y);
              // Inline function 'kotlin.math.sin' call
              var tmp$ret$5 = Math.sin(a_1);
              c.line_9t8458_k$(tmp_1, tmp_3, tmp_5, tmp_6 + tmp$ret$5 * r1, (pass === 0 ? 9.0 : 5.5) * (0.6 + 0.4 * big), pass === 0 ? -14140326 : -10180);
            }
             while (inductionVariable_0 < 16);
        }
         while (inductionVariable <= 1);
    }
    turned($this, c, 'sun_' + (on ? 1 : 0), x, y, 0.0, big / 3);
    if (on) {
      bow($this, c, px($this, x), px($this, y), 33 * big, 6.0, ($this.g_1.sunUntil_1 - $this.g_1.now_1 | 0) / a.hold_1, -12256);
    }
  }
  function drawTwin($this, c, a, f) {
    var x = lerp_0($this, a.wasX_1, a.seenX_1, f);
    var y = lerp_0($this, a.wasY_1, a.seenY_1, f);
    if (a.gone_1 ? true : !seen$default($this, x, y))
      return Unit_instance;
    c.disc_bwbyhn_k$(px($this, x), px($this, y) + 6.0, 17.0, 805306368);
    if (a.get_glass_irza6r_k$()) {
      c.save_fbe7h_k$();
      c.move_erq98h_k$(px($this, x), px($this, y));
      var inductionVariable = 0;
      if (inductionVariable <= 1)
        do {
          var pass = inductionVariable;
          inductionVariable = inductionVariable + 1 | 0;
          c.line_9t8458_k$(0.0, 24.0, 0.0, 43.0, pass === 0 ? 12.0 : 7.0, pass === 0 ? -14140326 : -1527760);
        }
         while (inductionVariable <= 1);
      c.scale_ba85bu_k$(0.92, 1.06);
      c.disc_bwbyhn_k$(0.0, 0.0, 31.0, -14140326);
      c.disc_bwbyhn_k$(0.0, 0.0, 29.0, -1527760);
      c.disc_bwbyhn_k$(0.0, 0.0, 24.5, -6657516);
      c.disc_bwbyhn_k$(0.0, 0.0, 23.0, -2821633);
      c.line_9t8458_k$(-15.0, 4.0, 4.0, -16.0, 4.0, -520093697);
      c.line_9t8458_k$(-7.0, 12.0, 13.0, -9.0, 2.5, -520093697);
      c.restore_a1ykhu_k$();
    }
    var hit = ($this.g_1.now_1 - a.clangAt_1 | 0) / 40.0;
    if (a.shield_1 < 0) {
      var tmp = a.skin_1 + '_edge';
      var tmp_0 = a.dir_1 * 90.0;
      // Inline function 'kotlin.math.sin' call
      var x_0 = a.step_1 * get_PI();
      var tmp$ret$0 = Math.sin(x_0);
      turned($this, c, tmp, x, y, tmp_0, 1.1 * (1 + 0.06 * tmp$ret$0));
    }
    var tmp_1;
    if (a.shield_1 >= 0) {
      var tmp_2;
      if (0.0 <= hit ? hit <= 1.0 : false) {
        // Inline function 'kotlin.math.sin' call
        var x_1 = hit * 12;
        tmp_2 = Math.sin(x_1) * 12 * (1 - hit);
      } else {
        tmp_2 = 0.0;
      }
      tmp_1 = 0.0 + tmp_2;
    } else {
      tmp_1 = a.dir_1 * 90.0;
    }
    var tmp_3 = tmp_1;
    var tmp_4 = a.shield_1 < 0 ? 1.1 : 1.0;
    // Inline function 'kotlin.math.sin' call
    var x_2 = a.step_1 * get_PI();
    var tmp$ret$2 = Math.sin(x_2);
    turned($this, c, a.skin_1, x, y, tmp_3, tmp_4 * (1 + 0.06 * tmp$ret$2));
  }
  function drawStone($this, c, a, f) {
    // Inline function 'kotlin.math.min' call
    var tmp = a.k_1 + f;
    var b = tmp / 9;
    var k = Math.min(1.0, b);
    var x = a.x_1 + dx(a.d_1) * k;
    var y = a.y_1 + dy(a.d_1) * k;
    if (!seen$default($this, x, y))
      return Unit_instance;
    c.line_9t8458_k$(px($this, x - dx(a.d_1) * 0.3), px($this, y - dy(a.d_1) * 0.3), px($this, x - dx(a.d_1) * 1.6), px($this, y - dy(a.d_1) * 1.6), 7.0, 1728053247);
    turned($this, c, 'stone', x, y, $this.clock_1 * 900 % 360, 1.25);
  }
  function drawLaps($this, c, a) {
    if ((a.on_1 ? ($this.g_1.now_1 - a.onAt_1 | 0) > 200 : false) ? true : !seen($this, a.get_x_1mhr67_k$(), a.get_y_1mhr68_k$(), 6.0))
      return Unit_instance;
    var inductionVariable = 0;
    var last = a.need_1;
    if (inductionVariable < last)
      do {
        var i = inductionVariable;
        inductionVariable = inductionVariable + 1 | 0;
        c.sprite_gv0sud_k$('horn_' + (i < a.done_1 ? 1 : 0), px($this, a.get_x_1mhr67_k$() + (i - (a.need_1 - 1 | 0) / 2.0) * 0.62), px($this, a.get_y_1mhr68_k$()));
      }
       while (inductionVariable < last);
  }
  function drawLamp($this, c, a) {
    if (!seen$default($this, a.x_1, a.y_1))
      return Unit_instance;
    c.sprite_gv0sud_k$(a.lit_1 ? 'lamp_on' + frame($this, 90, 0) : 'lamp_off', px($this, a.x_1), px($this, a.y_1));
  }
  function drawPortal($this, c, a) {
    if (!seen($this, a.x_1, a.y_1, 2.0))
      return Unit_instance;
    var tmp = 'portal_' + a.color_1;
    var tmp_0 = a.x_1;
    var tmp_1 = a.y_1;
    var tmp_2 = $this.clock_1 * 120 % 360;
    // Inline function 'kotlin.math.sin' call
    var x = $this.clock_1 * 4;
    var tmp$ret$0 = Math.sin(x);
    turned($this, c, tmp, tmp_0, tmp_1, tmp_2, 1 + 0.05 * tmp$ret$0);
  }
  function drawCrown($this, c) {
    var x = $this.g_1.crownX_1;
    var y = $this.g_1.crownY_1;
    if (!seen$default($this, x, y))
      return Unit_instance;
    // Inline function 'kotlin.math.sin' call
    var x_0 = $this.clock_1 * 2.4;
    var tmp = y + Math.sin(x_0) * 0.08;
    // Inline function 'kotlin.math.sin' call
    var x_1 = $this.clock_1 * 1.7;
    var tmp$ret$1 = Math.sin(x_1);
    turned($this, c, 'crown', x, tmp, tmp$ret$1 * 6, 1.25);
  }
  function drawSheep($this, c, a) {
    var tmp;
    if (a.hop_1 > 0) {
      // Inline function 'kotlin.math.min' call
      var tmp_0 = a.hop_1;
      var b = tmp_0 / 36;
      tmp = Math.min(1.0, b);
    } else {
      tmp = 0.0;
    }
    var k = tmp;
    var x = a.x_1 + (a.px_1 - a.x_1 | 0) * k;
    var y = a.y_1 + (a.py_1 - a.y_1 | 0) * k;
    if (!seen$default($this, x, y))
      return Unit_instance;
    var tmp0_safe_receiver = $this.g_1.seaOn_j16cr2_k$(a.x_1, a.y_1);
    if ((tmp0_safe_receiver == null ? null : tmp0_safe_receiver.dry_7vgxn1_k$(imul(a.y_1, $this.g_1.map_1.w_1) + a.x_1 | 0)) === false) {
      var inductionVariable = 0;
      if (inductionVariable < 8)
        do {
          var i = inductionVariable;
          inductionVariable = inductionVariable + 1 | 0;
          var tmp_1 = px($this, x);
          var tmp_2 = px($this, y);
          var tmp_3 = i * 45.0;
          // Inline function 'kotlin.math.sin' call
          var x_0 = $this.clock_1 * 3;
          var tmp$ret$1 = Math.sin(x_0);
          c.arc_5txd9y_k$(tmp_1, tmp_2, 25.0, 13.0, tmp_3 + tmp$ret$1 * 6, 45.5, (i % 2 | 0) === 0 ? -1554372 : -1);
        }
         while (inductionVariable < 8);
    }
    var tmp_4 = (a.hop_1 > 0 ? ((a.hop_1 / 6 | 0) & 1) === 0 : false) ? 'sheep1' : 'sheep0';
    var tmp_5 = a.face_1 * 90.0;
    var tmp_6;
    var containsArg = $this.g_1.now_1 - a.noAt_1 | 0;
    if (0 <= containsArg ? containsArg <= 130 : false) {
      // Inline function 'kotlin.math.sin' call
      var x_1 = ($this.g_1.now_1 - a.noAt_1 | 0) * 0.16;
      tmp_6 = Math.sin(x_1) * 16 * (1 - ($this.g_1.now_1 - a.noAt_1 | 0) / 130.0);
    } else {
      if (a.get_restless_xnp2ye_k$() ? a.hop_1 === 0 : false) {
        // Inline function 'kotlin.math.sin' call
        var x_2 = $this.clock_1 * 16;
        tmp_6 = Math.sin(x_2) * 9;
      } else {
        tmp_6 = 0.0;
      }
    }
    var tmp_7 = tmp_5 + tmp_6;
    // Inline function 'kotlin.math.sin' call
    var x_3 = k * get_PI();
    var tmp$ret$4 = Math.sin(x_3);
    turned($this, c, tmp_4, x, y, tmp_7, 1 + 0.08 * tmp$ret$4);
    var tmp2_safe_receiver = $this.pins_1.get_wei43m_k$(a);
    if (tmp2_safe_receiver == null)
      null;
    else {
      // Inline function 'kotlin.let' call
      // Inline function 'kotlin.contracts.contract' call
      removeAll(tmp2_safe_receiver, Scene$drawSheep$lambda($this));
      var iterator = tmp2_safe_receiver.iterator_jk1svi_k$();
      var index = 0;
      while (iterator.hasNext_bitz1p_k$()) {
        var i_0 = index;
        index = index + 1 | 0;
        var p = iterator.next_20eer_k$();
        var side = ((imul(i_0, 7) % 5 | 0) - 2 | 0) * 0.13;
        var d = p.second_1;
        // Inline function 'kotlin.math.min' call
        var b_0 = (9 - ($this.clock_1 - p.first_1)) / 1.5;
        var tmp$ret$5 = Math.min(1.0, b_0);
        c.alpha_laayra_k$(tmp$ret$5);
        turned$default($this, c, 'spear_stuck', x - dx(d) * 0.55 + dy(d) * side, y - dy(d) * 0.55 + dx(d) * side, d * 90.0 + side * 60);
      }
      c.alpha_laayra_k$(1.0);
    }
  }
  function drawTarget($this, c, a) {
    var x = a.get_midX_woqhcp_k$();
    var y = a.get_midY_woqhcq_k$();
    if (!seen($this, x, y, 3.0))
      return Unit_instance;
    var tmp;
    if (a.onAt_1 < 0) {
      tmp = 99.0;
    } else {
      var tmp_0 = $this.g_1.now_1 - a.onAt_1 | 0;
      tmp = imul(tmp_0, 5) / 1000.0;
    }
    var since = tmp;
    if (a.rope_1) {
      turned$default($this, c, a.on_1 ? 'rope_cut' : 'rope', x, y, a.upright_1 ? 90.0 : 0.0);
    } else {
      var tmp_1;
      if (since < 1.2) {
        // Inline function 'kotlin.math.sin' call
        var x_0 = since * 60;
        tmp_1 = Math.sin(x_0) * 0.09 * (1.2 - since);
      } else {
        tmp_1 = 0.0;
      }
      var shake = tmp_1;
      // Inline function 'kotlin.math.max' call
      var a_0 = a.x1__1 - a.x_1 | 0;
      var b = a.y1__1 - a.y_1 | 0;
      var big = 1.0 + 0.62 * Math.max(a_0, b);
      turned($this, c, 'gong_' + a.ch_1.color_1 + '_' + (a.on_1 ? 1 : 0), x + shake, y, 0.0, big);
      if (a.hold_1 > 0 ? !a.done_1 : false) {
        dial($this, c, px($this, x), px($this, y), 27 * big);
      }
      if (a.get_runs_wotxg1_k$()) {
        bow($this, c, px($this, x), px($this, y), 27 * big, 5.0, $this.g_1.left_wgzu6u_k$(a), Companion_getInstance_21().colorOf_guk6u8_k$(a.ch_1.color_1));
      }
      if (since < 0.8) {
        c.ring_nb459k_k$(px($this, x), px($this, y), 30 + since * 190, 4.0, Companion_getInstance_21().withAlpha_m188yu_k$(16766976, 0.7 - since * 0.85));
      }
    }
  }
  function drawStars($this, c) {
    var tmp0_iterator = $this.g_1.stars_1.iterator_jk1svi_k$();
    while (tmp0_iterator.hasNext_bitz1p_k$()) {
      var a = tmp0_iterator.next_20eer_k$();
      if (seen($this, a.x_1, a.y_1, 2.0)) {
        var on = a.ch_1.get_on_kntnrs_k$();
        var tmp;
        if (a.on_1 ? !on : false) {
          var tmp_0 = $this.g_1.now_1 - a.onAt_1 | 0;
          tmp = 1 - tmp_0 / 2600;
        } else {
          tmp = 1.0;
        }
        var left = tmp;
        var blink = ((a.on_1 ? !on : false) ? left < 0.25 : false) ? (numberToInt($this.clock_1 * 8) & 1) === 0 : false;
        var tmp_1 = (a.on_1 ? !blink : false) ? 'star_on' : 'star_off';
        var tmp_2 = a.x_1;
        var tmp_3 = a.y_1;
        var tmp_4 = a.on_1 ? $this.clock_1 * 40 % 360 : 0.0;
        var tmp_5;
        if (a.on_1) {
          // Inline function 'kotlin.math.sin' call
          var x = $this.clock_1 * 6;
          tmp_5 = 1.15 + 0.1 * Math.sin(x);
        } else {
          tmp_5 = 1.0;
        }
        turned($this, c, tmp_1, tmp_2, tmp_3, tmp_4, tmp_5);
        if (a.on_1 ? !on : false) {
          c.ring_nb459k_k$(px($this, a.x_1), px($this, a.y_1), 34 * left + 6, 3.0, Companion_getInstance_21().withAlpha_m188yu_k$(16774320, 0.8));
        }
      }
    }
    var tmp1_iterator = $this.sixes_1.iterator_jk1svi_k$();
    while (tmp1_iterator.hasNext_bitz1p_k$()) {
      var six = tmp1_iterator.next_20eer_k$();
      if (six.get_c1px32_k$(0).ch_1.get_on_kntnrs_k$()) {
        // Inline function 'kotlin.math.min' call
        var tmp_6 = $this.g_1.now_1;
        // Inline function 'kotlin.collections.maxOf' call
        var iterator = six.iterator_jk1svi_k$();
        if (!iterator.hasNext_bitz1p_k$())
          throw NoSuchElementException_init_$Create$();
        // Inline function 'com.davidsnake.game.journey.Scene.drawStars.<anonymous>' call
        var maxValue = iterator.next_20eer_k$().onAt_1;
        while (iterator.hasNext_bitz1p_k$()) {
          // Inline function 'com.davidsnake.game.journey.Scene.drawStars.<anonymous>' call
          var v = iterator.next_20eer_k$().onAt_1;
          if (compareTo(maxValue, v) < 0) {
            maxValue = v;
          }
        }
        var b = (tmp_6 - maxValue | 0) / 320.0;
        var k = Math.min(1.0, b);
        var inductionVariable = 0;
        if (inductionVariable <= 1)
          do {
            var tri = inductionVariable;
            inductionVariable = inductionVariable + 1 | 0;
            var inductionVariable_0 = 0;
            if (inductionVariable_0 <= 2)
              do {
                var e = inductionVariable_0;
                inductionVariable_0 = inductionVariable_0 + 1 | 0;
                var a_0 = six.get_c1px32_k$(tri + imul(2, e) | 0);
                var b_0 = six.get_c1px32_k$(tri + imul(2, (e + 1 | 0) % 3 | 0) | 0);
                var x1 = a_0.x_1 + (b_0.x_1 - a_0.x_1 | 0) * k;
                var y1 = a_0.y_1 + (b_0.y_1 - a_0.y_1 | 0) * k;
                c.line_9t8458_k$(px($this, a_0.x_1), px($this, a_0.y_1), px($this, x1), px($this, y1), 16.0, Companion_getInstance_21().withAlpha_m188yu_k$(7321599, 0.35));
                c.line_9t8458_k$(px($this, a_0.x_1), px($this, a_0.y_1), px($this, x1), px($this, y1), 6.0, Companion_getInstance_21().withAlpha_m188yu_k$(15398655, 0.95));
              }
               while (inductionVariable_0 <= 2);
          }
           while (inductionVariable <= 1);
      }
    }
  }
  function shows($this, ch) {
    var tmp;
    var tmp_0;
    var tmp_1;
    if (ch.get_on_kntnrs_k$()) {
      var tmp$ret$0;
      $l$block_0: {
        // Inline function 'kotlin.collections.none' call
        var this_0 = ch.sources_1;
        var tmp_2;
        if (isInterface(this_0, Collection)) {
          tmp_2 = this_0.isEmpty_y1axqb_k$();
        } else {
          tmp_2 = false;
        }
        if (tmp_2) {
          tmp$ret$0 = true;
          break $l$block_0;
        }
        var tmp0_iterator = this_0.iterator_jk1svi_k$();
        while (tmp0_iterator.hasNext_bitz1p_k$()) {
          var element = tmp0_iterator.next_20eer_k$();
          // Inline function 'com.davidsnake.game.journey.Scene.shows.<anonymous>' call
          var tmp_3;
          var tmp_4;
          if (element instanceof Tower) {
            tmp_4 = element.on_1;
          } else {
            tmp_4 = false;
          }
          if (tmp_4) {
            tmp_3 = ($this.g_1.now_1 - element.onAt_1 | 0) < 110;
          } else {
            tmp_3 = false;
          }
          if (tmp_3) {
            tmp$ret$0 = false;
            break $l$block_0;
          }
        }
        tmp$ret$0 = true;
      }
      tmp_1 = tmp$ret$0;
    } else {
      tmp_1 = false;
    }
    if (tmp_1) {
      tmp_0 = !falls($this, ch);
    } else {
      tmp_0 = false;
    }
    if (tmp_0) {
      tmp = true;
    } else {
      var tmp0_safe_receiver = $this.curtains_1.get_wei43m_k$(ch);
      tmp = (tmp0_safe_receiver == null ? null : tmp0_safe_receiver.target_1) === true;
    }
    return tmp;
  }
  function falls($this, ch) {
    var tmp;
    if ($this.falling_1.contains_aljjnj_k$(ch)) {
      var tmp$ret$0;
      $l$block_0: {
        // Inline function 'kotlin.collections.any' call
        var this_0 = ch.sources_1;
        var tmp_0;
        if (isInterface(this_0, Collection)) {
          tmp_0 = this_0.isEmpty_y1axqb_k$();
        } else {
          tmp_0 = false;
        }
        if (tmp_0) {
          tmp$ret$0 = false;
          break $l$block_0;
        }
        var tmp0_iterator = this_0.iterator_jk1svi_k$();
        while (tmp0_iterator.hasNext_bitz1p_k$()) {
          var element = tmp0_iterator.next_20eer_k$();
          // Inline function 'com.davidsnake.game.journey.Scene.falls.<anonymous>' call
          var tmp_1;
          if (element.get_on_kntnrs_k$()) {
            var containsArg = $this.g_1.now_1 - element.get_onAt_woru7v_k$() | 0;
            tmp_1 = 0 <= containsArg ? containsArg < 110 : false;
          } else {
            tmp_1 = false;
          }
          if (tmp_1) {
            tmp$ret$0 = true;
            break $l$block_0;
          }
        }
        tmp$ret$0 = false;
      }
      tmp = tmp$ret$0;
    } else {
      tmp = false;
    }
    return tmp;
  }
  function drawDecor($this, c, d) {
    var tmp;
    if (!(d.drift_1 === 0.0)) {
      // Inline function 'kotlin.math.sin' call
      var x = $this.clock_1 * 0.7 + d.phase_1;
      tmp = Math.sin(x) * d.drift_1;
    } else {
      tmp = 0.0;
    }
    var x_0 = d.x_1 + tmp;
    var tmp_0;
    if (!(d.drift_1 === 0.0)) {
      // Inline function 'kotlin.math.sin' call
      var x_1 = $this.clock_1 * 1.1 + imul(d.phase_1, 2);
      tmp_0 = Math.sin(x_1) * d.drift_1 * 0.6;
    } else {
      tmp_0 = 0.0;
    }
    var y = d.y_1 + tmp_0;
    var tmp_1;
    var tmp_2;
    if (!seen($this, x_0, y, 4.0) ? true : !(d.sea_1 == null) ? d.sea_1.t_1 < 0 : false) {
      tmp_2 = true;
    } else {
      var tmp0_safe_receiver = d.on_1;
      var tmp_3;
      if (tmp0_safe_receiver == null) {
        tmp_3 = null;
      } else {
        // Inline function 'kotlin.let' call
        // Inline function 'kotlin.contracts.contract' call
        // Inline function 'com.davidsnake.game.journey.Scene.drawDecor.<anonymous>' call
        tmp_3 = shows($this, tmp0_safe_receiver);
      }
      tmp_2 = tmp_3 === false;
    }
    if (tmp_2) {
      tmp_1 = true;
    } else {
      var tmp1_safe_receiver = d.off_1;
      var tmp_4;
      if (tmp1_safe_receiver == null) {
        tmp_4 = null;
      } else {
        // Inline function 'kotlin.let' call
        // Inline function 'kotlin.contracts.contract' call
        // Inline function 'com.davidsnake.game.journey.Scene.drawDecor.<anonymous>' call
        tmp_4 = shows($this, tmp1_safe_receiver);
      }
      tmp_1 = tmp_4 === true;
    }
    if (tmp_1)
      return Unit_instance;
    if ((!(d.fall_1 == null) ? !(d.off_1 == null) : false) ? falls($this, d.off_1) : false) {
      // Inline function 'kotlin.let' call
      // Inline function 'kotlin.collections.maxOf' call
      // Inline function 'kotlin.collections.filter' call
      // Inline function 'kotlin.collections.filterTo' call
      var this_0 = d.off_1.sources_1;
      var destination = ArrayList_init_$Create$();
      var tmp0_iterator = this_0.iterator_jk1svi_k$();
      while (tmp0_iterator.hasNext_bitz1p_k$()) {
        var element = tmp0_iterator.next_20eer_k$();
        // Inline function 'com.davidsnake.game.journey.Scene.drawDecor.<anonymous>' call
        if (element.get_on_kntnrs_k$()) {
          destination.add_utx5q5_k$(element);
        }
      }
      var iterator = destination.iterator_jk1svi_k$();
      if (!iterator.hasNext_bitz1p_k$())
        throw NoSuchElementException_init_$Create$();
      // Inline function 'com.davidsnake.game.journey.Scene.drawDecor.<anonymous>' call
      var it = iterator.next_20eer_k$();
      var maxValue = $this.g_1.now_1 - it.get_onAt_woru7v_k$() | 0;
      while (iterator.hasNext_bitz1p_k$()) {
        // Inline function 'com.davidsnake.game.journey.Scene.drawDecor.<anonymous>' call
        var it_0 = iterator.next_20eer_k$();
        var v = $this.g_1.now_1 - it_0.get_onAt_woru7v_k$() | 0;
        if (compareTo(maxValue, v) < 0) {
          maxValue = v;
        }
      }
      // Inline function 'kotlin.contracts.contract' call
      // Inline function 'com.davidsnake.game.journey.Scene.drawDecor.<anonymous>' call
      var it_1 = maxValue;
      var k = coerceIn(it_1 / 110.0, 0.0, 1.0);
      var tmp2_container = d.fall_1;
      // Inline function 'kotlin.collections.component1' call
      var x0 = tmp2_container.get_c1px32_k$(0);
      // Inline function 'kotlin.collections.component2' call
      var y0 = tmp2_container.get_c1px32_k$(1);
      // Inline function 'kotlin.collections.component3' call
      var x1 = tmp2_container.get_c1px32_k$(2);
      // Inline function 'kotlin.collections.component4' call
      var y1 = tmp2_container.get_c1px32_k$(3);
      // Inline function 'kotlin.collections.component5' call
      var deg = tmp2_container.get_c1px32_k$(4);
      c.save_fbe7h_k$();
      c.move_erq98h_k$(px($this, x0 + (x1 - x0) * k * k), px($this, y0 + (y1 - y0) * k * k));
      c.turn_l73chh_k$(deg * k * k * k);
      c.sprite_gv0sud_k$(d.sprite_1, (d.x_1 - x0) * 48, (d.y_1 - y0) * 48);
      c.restore_a1ykhu_k$();
      return Unit_instance;
    }
    var tmp3_safe_receiver = d.on_1;
    var tmp_5;
    if (tmp3_safe_receiver == null) {
      tmp_5 = null;
    } else {
      // Inline function 'kotlin.let' call
      // Inline function 'kotlin.contracts.contract' call
      // Inline function 'com.davidsnake.game.journey.Scene.drawDecor.<anonymous>' call
      tmp_5 = $this.began_1.get_wei43m_k$(tmp3_safe_receiver);
    }
    var tmp4_safe_receiver = tmp_5;
    var tmp_6;
    if (tmp4_safe_receiver == null) {
      tmp_6 = null;
    } else {
      // Inline function 'kotlin.let' call
      // Inline function 'kotlin.contracts.contract' call
      // Inline function 'com.davidsnake.game.journey.Scene.drawDecor.<anonymous>' call
      tmp_6 = numberToInt(($this.clock_1 - tmp4_safe_receiver) * 1000 / d.ms_1);
    }
    var tmp5_elvis_lhs = tmp_6;
    var step = tmp5_elvis_lhs == null ? numberToInt($this.clock_1 * 1000 / d.ms_1) + d.phase_1 | 0 : tmp5_elvis_lhs;
    var tmp_7;
    if (d.frames_1 > 1) {
      var tmp_8;
      if (d.once_1) {
        // Inline function 'kotlin.math.min' call
        var b = d.frames_1 - 1 | 0;
        tmp_8 = Math.min(step, b);
      } else {
        tmp_8 = step % d.frames_1 | 0;
      }
      tmp_7 = d.sprite_1 + tmp_8;
    } else {
      tmp_7 = d.sprite_1;
    }
    var name = tmp_7;
    // Inline function 'kotlin.math.sin' call
    var x_2 = $this.clock_1 * 1.6 + d.phase_1;
    var a = Math.sin(x_2) * d.sway_1 + $this.clock_1 * d.spin_1;
    var tmp_9;
    if (d.flip_1) {
      // Inline function 'kotlin.math.cos' call
      var x_3 = $this.clock_1 * 0.7 + d.phase_1;
      tmp_9 = Math.cos(x_3) * 6;
    } else {
      tmp_9 = 1.0;
    }
    var way = tmp_9;
    var there = d.shy_1 <= 0.0 ? 1.0 : coerceIn(($this.g_1.distance_jqckuj_k$(x_0, y) - d.shy_1) / 1.6, 0.0, 1.0);
    if (there <= 0.0)
      return Unit_instance;
    if (there < 1.0) {
      c.alpha_laayra_k$(there);
    }
    if (!(d.shade_1 == null)) {
      drawDecor$one(a, way, c, $this, d.shade_1, x_0 + d.shadeX_1, y + d.shadeY_1);
    }
    drawDecor$one(a, way, c, $this, name, x_0, y);
    if (there < 1.0) {
      c.alpha_laayra_k$(1.0);
    }
  }
  function sourceOf($this, w) {
    var tmp$ret$1;
    $l$block: {
      // Inline function 'kotlin.collections.firstOrNull' call
      var tmp0_iterator = w.ch_1.sources_1.iterator_jk1svi_k$();
      while (tmp0_iterator.hasNext_bitz1p_k$()) {
        var element = tmp0_iterator.next_20eer_k$();
        // Inline function 'com.davidsnake.game.journey.Scene.sourceOf.<anonymous>' call
        var tmp;
        if (isInterface(element, Placed)) {
          tmp = element.has_b7tqee_k$(numberToInt(w.pts_1.get_c1px32_k$(0).first_1), numberToInt(w.pts_1.get_c1px32_k$(0).second_1));
        } else {
          tmp = false;
        }
        if (tmp) {
          tmp$ret$1 = element;
          break $l$block;
        }
      }
      tmp$ret$1 = null;
    }
    return tmp$ret$1;
  }
  function lengthOf($this, w) {
    // Inline function 'kotlin.collections.sumOf' call
    var sum = 0.0;
    var tmp0_iterator = until(1, w.pts_1.get_size_woubt6_k$()).iterator_jk1svi_k$();
    while (tmp0_iterator.hasNext_bitz1p_k$()) {
      var element = tmp0_iterator.next_20eer_k$();
      var tmp = sum;
      // Inline function 'com.davidsnake.game.journey.Scene.lengthOf.<anonymous>' call
      // Inline function 'kotlin.math.abs' call
      var x = w.pts_1.get_c1px32_k$(element).first_1 - w.pts_1.get_c1px32_k$(element - 1 | 0).first_1;
      var tmp_0 = Math.abs(x);
      // Inline function 'kotlin.math.abs' call
      var x_0 = w.pts_1.get_c1px32_k$(element).second_1 - w.pts_1.get_c1px32_k$(element - 1 | 0).second_1;
      sum = tmp + (tmp_0 + Math.abs(x_0));
    }
    return sum;
  }
  function along_0($this, w, d) {
    var left = d;
    var inductionVariable = 1;
    var last = w.pts_1.get_size_woubt6_k$();
    if (inductionVariable < last)
      do {
        var i = inductionVariable;
        inductionVariable = inductionVariable + 1 | 0;
        var a = w.pts_1.get_c1px32_k$(i - 1 | 0);
        var b = w.pts_1.get_c1px32_k$(i);
        // Inline function 'kotlin.math.abs' call
        var x = a.first_1 - b.first_1;
        var tmp = Math.abs(x);
        // Inline function 'kotlin.math.abs' call
        var x_0 = a.second_1 - b.second_1;
        var len = tmp + Math.abs(x_0);
        if (left <= len) {
          var k = len > 0.0 ? left / len : 0.0;
          return new Pair(a.first_1 + (b.first_1 - a.first_1) * k, a.second_1 + (b.second_1 - a.second_1) * k);
        }
        left = left - len;
      }
       while (inductionVariable < last);
    return null;
  }
  function burnt($this, w) {
    var tmp = sourceOf($this, w);
    var tmp0_elvis_lhs = (!(tmp == null) ? isInterface(tmp, Timed) : false) ? tmp : null;
    var tmp_0;
    if (tmp0_elvis_lhs == null) {
      return -1.0;
    } else {
      tmp_0 = tmp0_elvis_lhs;
    }
    var b = tmp_0;
    return b.get_runs_wotxg1_k$() ? (1 - $this.g_1.left_wgzu6u_k$(b)) * lengthOf($this, w) : -1.0;
  }
  function drawWire($this, c, w) {
    var tmp$ret$0;
    $l$block_0: {
      // Inline function 'kotlin.collections.none' call
      var this_0 = w.pts_1;
      var tmp;
      if (isInterface(this_0, Collection)) {
        tmp = this_0.isEmpty_y1axqb_k$();
      } else {
        tmp = false;
      }
      if (tmp) {
        tmp$ret$0 = true;
        break $l$block_0;
      }
      var tmp0_iterator = this_0.iterator_jk1svi_k$();
      while (tmp0_iterator.hasNext_bitz1p_k$()) {
        var element = tmp0_iterator.next_20eer_k$();
        // Inline function 'com.davidsnake.game.journey.Scene.drawWire.<anonymous>' call
        if (seen($this, element.first_1, element.second_1, 20.0)) {
          tmp$ret$0 = false;
          break $l$block_0;
        }
      }
      tmp$ret$0 = true;
    }
    if (tmp$ret$0)
      return Unit_instance;
    var col = Companion_getInstance_21().colorOf_guk6u8_k$(w.ch_1.color_1);
    var src = sourceOf($this, w);
    var tmp1_elvis_lhs = src == null ? null : src.get_on_kntnrs_k$();
    var on = tmp1_elvis_lhs == null ? w.ch_1.get_on_kntnrs_k$() : tmp1_elvis_lhs;
    var gone = burnt($this, w);
    var inductionVariable = 0;
    if (inductionVariable <= 2)
      do {
        var pass = inductionVariable;
        inductionVariable = inductionVariable + 1 | 0;
        var d = 0.0;
        var inductionVariable_0 = 0;
        var last = w.pts_1.get_size_woubt6_k$() - 1 | 0;
        if (inductionVariable_0 < last)
          do {
            var i = inductionVariable_0;
            inductionVariable_0 = inductionVariable_0 + 1 | 0;
            var a = w.pts_1.get_c1px32_k$(i);
            var b = w.pts_1.get_c1px32_k$(i + 1 | 0);
            // Inline function 'kotlin.math.abs' call
            var x = a.first_1 - b.first_1;
            var tmp_0 = Math.abs(x);
            // Inline function 'kotlin.math.abs' call
            var x_0 = a.second_1 - b.second_1;
            var len = tmp_0 + Math.abs(x_0);
            switch (pass) {
              case 0:
                drawWire$piece(c, $this, a, b, pass, 0.0, 1.0, 956301311);
                break;
              case 1:
                drawWire$piece(c, $this, a, b, pass, 0.0, 1.0, 2013265920);
                break;
              default:
                var k = len > 0.0 ? coerceIn((gone - d) / len, 0.0, 1.0) : 0.0;
                drawWire$piece(c, $this, a, b, pass, 0.0, k, -1876682220);
                drawWire$piece(c, $this, a, b, pass, k, 1.0, on ? col : Companion_getInstance_21().withAlpha_m188yu_k$(col, 0.5));
                break;
            }
            d = d + len;
          }
           while (inductionVariable_0 < last);
      }
       while (inductionVariable <= 2);
    var tmp6_elvis_lhs = src == null ? null : src.get_onAt_woru7v_k$();
    var at = tmp6_elvis_lhs == null ? -1 : tmp6_elvis_lhs;
    if (on ? at >= 0 : false) {
      var tmp_1 = $this.g_1.now_1 - at | 0;
      var tmp7_safe_receiver = along_0($this, w, imul(tmp_1, 5) / 1000.0 * 26);
      if (tmp7_safe_receiver == null)
        null;
      else {
        // Inline function 'kotlin.let' call
        // Inline function 'kotlin.contracts.contract' call
        var x_1 = tmp7_safe_receiver.component1_7eebsc_k$();
        var y = tmp7_safe_receiver.component2_7eebsb_k$();
        c.disc_bwbyhn_k$(px($this, x_1), px($this, y), 13.0, Companion_getInstance_21().withAlpha_m188yu_k$(col, 0.5));
        c.disc_bwbyhn_k$(px($this, x_1), px($this, y), 7.0, -1);
      }
    }
    if (gone >= 0.0) {
      var tmp8_safe_receiver = along_0($this, w, gone);
      if (tmp8_safe_receiver == null)
        null;
      else {
        // Inline function 'kotlin.let' call
        // Inline function 'kotlin.contracts.contract' call
        var x_2 = tmp8_safe_receiver.component1_7eebsc_k$();
        var y_0 = tmp8_safe_receiver.component2_7eebsb_k$();
        // Inline function 'kotlin.math.sin' call
        var x_3 = $this.clock_1 * 47;
        var tmp_2 = 3 * Math.sin(x_3);
        // Inline function 'kotlin.math.sin' call
        var x_4 = $this.clock_1 * 31;
        var glow = tmp_2 + 2 * Math.sin(x_4);
        c.disc_bwbyhn_k$(px($this, x_2), px($this, y_0), 17.0 + glow, 1728027168);
        c.disc_bwbyhn_k$(px($this, x_2), px($this, y_0), 9.0 + glow * 0.4, -12224);
        c.disc_bwbyhn_k$(px($this, x_2), px($this, y_0), 4.5, -1);
      }
    }
  }
  function dial($this, c, x, y, r) {
    c.ring_nb459k_k$(x, y, r, 9.0, -1341122520);
    var inductionVariable = 0;
    if (inductionVariable < 12)
      do {
        var i = inductionVariable;
        inductionVariable = inductionVariable + 1 | 0;
        var a = i * get_PI() / 6;
        var long = (i % 3 | 0) === 0;
        // Inline function 'kotlin.math.sin' call
        var u = Math.sin(a);
        // Inline function 'kotlin.math.cos' call
        var v = -Math.cos(a);
        c.line_9t8458_k$(x + u * (r - (long ? 4.0 : 2.5)), y + v * (r - (long ? 4.0 : 2.5)), x + u * (r + (long ? 4.0 : 2.5)), y + v * (r + (long ? 4.0 : 2.5)), long ? 3.4 : 2.4, -1);
      }
       while (inductionVariable < 12);
  }
  function drawPlate($this, c, b) {
    if (b.x1__1 > b.x_1 ? true : b.y1__1 > b.y_1) {
      var x = px($this, b.x_1) - 20.5;
      var y = px($this, b.y_1) - 22.0 + (b.on_1 ? 2.0 : 0.0);
      var w = (b.x1__1 - b.x_1 | 0) * 48.0 + 41.0;
      var h = (b.y1__1 - b.y_1 | 0) * 48.0 + (b.on_1 ? 41.0 : 44.0);
      c.box_6fpasd_k$(x - 1.5, y - 1.5, w + 3.0, h + 3.0, -14140326);
      c.box_6fpasd_k$(x, y, w, h, b.on_1 ? -10462122 : -3225416);
    }
    // Inline function 'com.davidsnake.game.journey.Scene.each' call
    var inductionVariable = b.get_y_1mhr68_k$();
    var last = b.get_y1_kntnkv_k$();
    if (inductionVariable <= last)
      do {
        var y_0 = inductionVariable;
        inductionVariable = inductionVariable + 1 | 0;
        var inductionVariable_0 = b.get_x_1mhr67_k$();
        var last_0 = b.get_x1_kntnlq_k$();
        if (inductionVariable_0 <= last_0)
          do {
            var x_0 = inductionVariable_0;
            inductionVariable_0 = inductionVariable_0 + 1 | 0;
            // Inline function 'com.davidsnake.game.journey.Scene.drawPlate.<anonymous>' call
            var x_1 = x_0;
            var y_1 = y_0;
            c.sprite_gv0sud_k$('plate_' + b.ch_1.color_1 + '_' + (b.on_1 ? 1 : 0), px($this, x_1), px($this, y_1));
          }
           while (!(x_0 === last_0));
      }
       while (!(y_0 === last));
    var col = Companion_getInstance_21().colorOf_guk6u8_k$(b.ch_1.color_1);
    var inductionVariable_1 = b.y_1;
    var last_1 = b.y1__1;
    if (inductionVariable_1 <= last_1)
      do {
        var y_2 = inductionVariable_1;
        inductionVariable_1 = inductionVariable_1 + 1 | 0;
        var inductionVariable_2 = b.x_1;
        var last_2 = b.x1__1;
        if (inductionVariable_2 <= last_2)
          do {
            var x_2 = inductionVariable_2;
            inductionVariable_2 = inductionVariable_2 + 1 | 0;
            if (x_2 < b.x1__1) {
              c.box_6fpasd_k$(px($this, x_2 + 0.5) - 14.0, px($this, y_2) - (b.on_1 ? 8.0 : 10.0), 28.0, b.on_1 ? 16.0 : 19.0, b.on_1 ? col : Companion_getInstance_21().withAlpha_m188yu_k$(col, 0.85));
            }
            if (y_2 < b.y1__1) {
              c.box_6fpasd_k$(px($this, x_2) - (b.on_1 ? 8.0 : 10.0), px($this, y_2 + 0.5) - 14.0, b.on_1 ? 16.0 : 20.0, 28.0, b.on_1 ? col : Companion_getInstance_21().withAlpha_m188yu_k$(col, 0.85));
            }
          }
           while (!(x_2 === last_2));
      }
       while (!(y_2 === last_1));
  }
  function glimmer($this, c, w, k) {
    var tmp$ret$0;
    $l$block_0: {
      // Inline function 'kotlin.collections.none' call
      var this_0 = w.pts_1;
      var tmp;
      if (isInterface(this_0, Collection)) {
        tmp = this_0.isEmpty_y1axqb_k$();
      } else {
        tmp = false;
      }
      if (tmp) {
        tmp$ret$0 = true;
        break $l$block_0;
      }
      var tmp0_iterator = this_0.iterator_jk1svi_k$();
      while (tmp0_iterator.hasNext_bitz1p_k$()) {
        var element = tmp0_iterator.next_20eer_k$();
        // Inline function 'com.davidsnake.game.journey.Scene.glimmer.<anonymous>' call
        if (seen($this, element.first_1, element.second_1, 20.0)) {
          tmp$ret$0 = false;
          break $l$block_0;
        }
      }
      tmp$ret$0 = true;
    }
    if (tmp$ret$0)
      return Unit_instance;
    var inductionVariable = 1;
    var last = w.pts_1.get_size_woubt6_k$();
    if (inductionVariable < last)
      do {
        var i = inductionVariable;
        inductionVariable = inductionVariable + 1 | 0;
        c.line_9t8458_k$(px($this, w.pts_1.get_c1px32_k$(i - 1 | 0).first_1), px($this, w.pts_1.get_c1px32_k$(i - 1 | 0).second_1), px($this, w.pts_1.get_c1px32_k$(i).first_1), px($this, w.pts_1.get_c1px32_k$(i).second_1), 4.0, Companion_getInstance_21().withAlpha_m188yu_k$(Companion_getInstance_21().colorOf_guk6u8_k$(w.ch_1.color_1), 0.28 * k));
      }
       while (inductionVariable < last);
  }
  function bow($this, c, x, y, r, width, left, color) {
    c.ring_nb459k_k$(x, y, r, width + 3.0, 2013265920);
    c.arc_5txd9y_k$(x, y, r, width, 360 * (1 - left), 360 * left, color);
  }
  function drawClock($this, c, a) {
    if ((a.latched_1 ? true : a.ch_1 == null) ? true : a.not_1 ? a.open_1 > 0.7 : a.open_1 <= 0.3)
      return Unit_instance;
    drawClock_0($this, c, a.ch_1, (a.x0__1 + a.x1__1 | 0) / 2.0, (a.y0__1 + a.y1__1 | 0) / 2.0, a.not_1);
  }
  function drawClock_0($this, c, ch, x, y, shut) {
    var tmp$ret$7;
    $l$block_0: {
      // Inline function 'kotlin.collections.minByOrNull' call
      // Inline function 'kotlin.collections.filter' call
      // Inline function 'kotlin.collections.mapNotNull' call
      // Inline function 'kotlin.collections.mapNotNullTo' call
      var this_0 = ch.sources_1;
      var destination = ArrayList_init_$Create$();
      // Inline function 'kotlin.collections.forEach' call
      var tmp0_iterator = this_0.iterator_jk1svi_k$();
      while (tmp0_iterator.hasNext_bitz1p_k$()) {
        var element = tmp0_iterator.next_20eer_k$();
        // Inline function 'kotlin.collections.mapNotNullTo.<anonymous>' call
        // Inline function 'com.davidsnake.game.journey.Scene.drawClock.<anonymous>' call
        var tmp0_safe_receiver = isInterface(element, Timed) ? element : null;
        if (tmp0_safe_receiver == null)
          null;
        else {
          // Inline function 'kotlin.let' call
          // Inline function 'kotlin.contracts.contract' call
          destination.add_utx5q5_k$(tmp0_safe_receiver);
        }
      }
      // Inline function 'kotlin.collections.filterTo' call
      var destination_0 = ArrayList_init_$Create$();
      var tmp0_iterator_0 = destination.iterator_jk1svi_k$();
      while (tmp0_iterator_0.hasNext_bitz1p_k$()) {
        var element_0 = tmp0_iterator_0.next_20eer_k$();
        // Inline function 'com.davidsnake.game.journey.Scene.drawClock.<anonymous>' call
        if (element_0.get_runs_wotxg1_k$()) {
          destination_0.add_utx5q5_k$(element_0);
        }
      }
      var iterator = destination_0.iterator_jk1svi_k$();
      if (!iterator.hasNext_bitz1p_k$()) {
        tmp$ret$7 = null;
        break $l$block_0;
      }
      var minElem = iterator.next_20eer_k$();
      if (!iterator.hasNext_bitz1p_k$()) {
        tmp$ret$7 = minElem;
        break $l$block_0;
      }
      // Inline function 'com.davidsnake.game.journey.Scene.drawClock.<anonymous>' call
      var it = minElem;
      var minValue = $this.g_1.left_wgzu6u_k$(it) * $this.g_1.holdOf_312es9_k$(it);
      do {
        var e = iterator.next_20eer_k$();
        // Inline function 'com.davidsnake.game.journey.Scene.drawClock.<anonymous>' call
        var v = $this.g_1.left_wgzu6u_k$(e) * $this.g_1.holdOf_312es9_k$(e);
        if (compareTo(minValue, v) > 0) {
          minElem = e;
          minValue = v;
        }
      }
       while (iterator.hasNext_bitz1p_k$());
      tmp$ret$7 = minElem;
    }
    var tmp0_elvis_lhs = tmp$ret$7;
    var tmp;
    if (tmp0_elvis_lhs == null) {
      return Unit_instance;
    } else {
      tmp = tmp0_elvis_lhs;
    }
    var b = tmp;
    if (seen($this, x, y, 2.0)) {
      clock($this, c, b, px($this, x), px($this, y), 1.0, shut);
    }
  }
  function drawClock$default($this, c, ch, x, y, shut, $super) {
    shut = shut === VOID ? false : shut;
    return drawClock_0($this, c, ch, x, y, shut);
  }
  function clock($this, c, b, x, y, scale, calm) {
    return clock_0($this, c, $this.g_1.left_wgzu6u_k$(b), $this.g_1.holdOf_312es9_k$(b), b.get_ch_knto2a_k$().color_1, x, y, scale, calm);
  }
  function clock$default($this, c, b, x, y, scale, calm, $super) {
    calm = calm === VOID ? false : calm;
    return clock($this, c, b, x, y, scale, calm);
  }
  function clock_0($this, c, left, of, color, x, y, scale, calm) {
    var tmp = left * of;
    var s = tmp * 5 / 1000.0;
    var urgent = s < 3.0 ? !calm : false;
    var beat = $this.g_1.get_stopped_twbk0s_k$() ? 1.0 : 1 - (urgent ? s * 2 % 1.0 : (s + 0.5) % 1.0);
    var tmp_0 = urgent ? 0.28 : 0.1;
    // Inline function 'kotlin.math.max' call
    var b = 1 - beat * 3;
    var size = scale * (1.0 + tmp_0 * Math.max(0.0, b));
    c.save_fbe7h_k$();
    c.move_erq98h_k$(x, y);
    c.scale_ba85bu_k$(size, size);
    c.disc_bwbyhn_k$(0.0, 0.0, 27.0, -15722456);
    c.disc_bwbyhn_k$(0.0, 0.0, 23.5, $this.g_1.get_stopped_twbk0s_k$() ? -3408 : urgent ? -5662 : -1);
    c.arc_5txd9y_k$(0.0, 0.0, 11.75, 23.5, 360 * (1 - left), 360 * left, urgent ? ensureNotNull(Companion_getInstance_21().COLORS_1.get_wei43m_k$('red')) : Companion_getInstance_21().colorOf_guk6u8_k$(color));
    if ($this.g_1.get_stopped_twbk0s_k$()) {
      // Inline function 'kotlin.intArrayOf' call
      var indexedObject = new Int32Array([-1, 1]);
      var inductionVariable = 0;
      var last = indexedObject.length;
      while (inductionVariable < last) {
        var side = indexedObject[inductionVariable];
        inductionVariable = inductionVariable + 1 | 0;
        c.box_6fpasd_k$(side * 7.0 - 3.5, -10.0, 7.0, 20.0, -15722456);
      }
    } else {
      // Inline function 'kotlin.math.max' call
      var b_0 = numberToInt(s + 0.5);
      var tmp$ret$2 = Math.max(1, b_0);
      outlined($this, c, '' + tmp$ret$2, 0.0, 10.0, 29.0, -1, 1.0, 0);
    }
    c.restore_a1ykhu_k$();
  }
  function clock$default_0($this, c, left, of, color, x, y, scale, calm, $super) {
    calm = calm === VOID ? false : calm;
    return clock_0($this, c, left, of, color, x, y, scale, calm);
  }
  function drawBridge($this, c, b) {
    if (((b.bare_1 ? true : b.out_1 <= 0.0) ? true : falls($this, b.ch_1)) ? true : !seen($this, (b.x0__1 + b.x1__1 | 0) / 2.0, (b.y0__1 + b.y1__1 | 0) / 2.0, 14.0))
      return Unit_instance;
    var across = !(dx(b.dir_1) === 0);
    var inductionVariable = b.y0__1;
    var last = b.y1__1;
    if (inductionVariable <= last)
      do {
        var y = inductionVariable;
        inductionVariable = inductionVariable + 1 | 0;
        var inductionVariable_0 = b.x0__1;
        var last_0 = b.x1__1;
        if (inductionVariable_0 <= last_0)
          $l$loop: do {
            var x = inductionVariable_0;
            inductionVariable_0 = inductionVariable_0 + 1 | 0;
            var k = b.out_1 - b.row_adq2zq_k$(x, y);
            if (k <= 0.0)
              continue $l$loop;
            var edge = across ? (y === b.y0__1 ? 1 : 0) + (y === b.y1__1 ? 2 : 0) | 0 : (x === b.x0__1 ? 1 : 0) + (x === b.x1__1 ? 2 : 0) | 0;
            var pop = k < 1.0 ? k : 1.0;
            // Inline function 'kotlin.math.min' call
            var b_0 = k * 1.5;
            var tmp$ret$0 = Math.min(1.0, b_0);
            c.alpha_laayra_k$(tmp$ret$0);
            c.save_fbe7h_k$();
            c.move_erq98h_k$(px($this, x), px($this, y));
            if (!across) {
              c.turn_l73chh_k$(90.0);
            }
            var size = 1.03 * (0.6 + 0.4 * pop);
            c.scale_ba85bu_k$(size, size);
            c.sprite_gv0sud_k$('plank', 0.0, 0.0);
            if (!((edge & (across ? 1 : 2)) === 0)) {
              c.sprite_gv0sud_k$('rail', 0.0, -22.0);
            }
            if (!((edge & (across ? 2 : 1)) === 0)) {
              c.sprite_gv0sud_k$('rail', 0.0, 22.0);
            }
            c.restore_a1ykhu_k$();
          }
           while (!(x === last_0));
      }
       while (!(y === last));
    c.alpha_laayra_k$(1.0);
  }
  function socketAt($this, a, i) {
    var n = a.need_1;
    var cols = n > 6 ? 2 : 1;
    var rows = ((n + cols | 0) - 1 | 0) / cols | 0;
    var r = i % rows | 0;
    var col = i / rows | 0;
    var u = ((r + 0.5) / rows - 0.5) * (a.vertical_1 ? (a.y1__1 - a.y0__1 | 0) + 0.9 : (a.x1__1 - a.x0__1 | 0) + 0.9);
    var v = cols === 1 ? 0.0 : (col - 0.5) * 0.44;
    var mx = (a.x0__1 + a.x1__1 | 0) / 2.0;
    var my = (a.y0__1 + a.y1__1 | 0) / 2.0;
    return a.vertical_1 ? new Pair(mx + v, my + u) : new Pair(mx + u, my + v);
  }
  function pegsOf($this, x, y) {
    var tmp$ret$1;
    $l$block: {
      // Inline function 'kotlin.collections.firstOrNull' call
      var tmp0_iterator = $this.g_1.gates_1.iterator_jk1svi_k$();
      while (tmp0_iterator.hasNext_bitz1p_k$()) {
        var element = tmp0_iterator.next_20eer_k$();
        // Inline function 'com.davidsnake.game.journey.Scene.pegsOf.<anonymous>' call
        if ((element.x0__1 + element.x1__1 | 0) / 2.0 === x ? (element.y0__1 + element.y1__1 | 0) / 2.0 === y : false) {
          tmp$ret$1 = element;
          break $l$block;
        }
      }
      tmp$ret$1 = null;
    }
    var tmp0_safe_receiver = tmp$ret$1;
    if (tmp0_safe_receiver == null)
      null;
    else {
      // Inline function 'kotlin.let' call
      // Inline function 'kotlin.contracts.contract' call
      return pegs($this, tmp0_safe_receiver);
    }
    var tmp$ret$4;
    $l$block_0: {
      // Inline function 'kotlin.collections.firstOrNull' call
      var tmp0_iterator_0 = $this.g_1.bridges_1.iterator_jk1svi_k$();
      while (tmp0_iterator_0.hasNext_bitz1p_k$()) {
        var element_0 = tmp0_iterator_0.next_20eer_k$();
        // Inline function 'com.davidsnake.game.journey.Scene.pegsOf.<anonymous>' call
        if ((element_0.x0__1 + element_0.x1__1 | 0) / 2.0 === x ? (element_0.y0__1 + element_0.y1__1 | 0) / 2.0 === y : false) {
          tmp$ret$4 = element_0;
          break $l$block_0;
        }
      }
      tmp$ret$4 = null;
    }
    var tmp1_safe_receiver = tmp$ret$4;
    var tmp;
    if (tmp1_safe_receiver == null) {
      tmp = null;
    } else {
      // Inline function 'kotlin.let' call
      // Inline function 'kotlin.contracts.contract' call
      // Inline function 'com.davidsnake.game.journey.Scene.pegsOf.<anonymous>' call
      tmp = tmp1_safe_receiver.bare_1 ? null : pegs_0($this, tmp1_safe_receiver);
    }
    var tmp2_elvis_lhs = tmp;
    return tmp2_elvis_lhs == null ? emptyList() : tmp2_elvis_lhs;
  }
  function pegs($this, a) {
    return a.vertical_1 ? listOf_0([new Pair(a.x0__1, a.y0__1 - 1.0), new Pair(a.x0__1, a.y1__1 + 1.0)]) : listOf_0([new Pair(a.x0__1 - 1.0, a.y0__1), new Pair(a.x1__1 + 1.0, a.y0__1)]);
  }
  function pegs_0($this, b) {
    var x0 = b.x0__1 - 0.5;
    var x1 = b.x1__1 + 0.5;
    var y0 = b.y0__1 - 0.5;
    var y1 = b.y1__1 + 0.5;
    return listOf_0([new Pair(x0, y0), new Pair(x1, y0), new Pair(x0, y1), new Pair(x1, y1)]);
  }
  function drawPegs($this, c, at, keptAt) {
    if (keptAt < 0)
      return Unit_instance;
    // Inline function 'kotlin.math.min' call
    var b = ($this.g_1.now_1 - keptAt | 0) / 24.0;
    var k = Math.min(1.0, b);
    var r = k < 1.0 ? 9.5 + 9 * (1 - k) : 9.5;
    var tmp0_iterator = at.iterator_jk1svi_k$();
    while (tmp0_iterator.hasNext_bitz1p_k$()) {
      var tmp1_loop_parameter = tmp0_iterator.next_20eer_k$();
      var x = tmp1_loop_parameter.component1_7eebsc_k$();
      var y = tmp1_loop_parameter.component2_7eebsb_k$();
      if (seen$default($this, x, y)) {
        c.disc_bwbyhn_k$(px($this, x), px($this, y), r + 2.5, -14140326);
        c.disc_bwbyhn_k$(px($this, x), px($this, y), r, -15844);
        c.disc_bwbyhn_k$(px($this, x) - r * 0.28, px($this, y) - r * 0.32, r * 0.36, -2360);
      }
    }
  }
  function drawGate($this, c, a) {
    var mx = (a.x0__1 + a.x1__1 | 0) / 2.0;
    var my = (a.y0__1 + a.y1__1 | 0) / 2.0;
    if (!seen($this, mx, my, 5.0))
      return Unit_instance;
    if (a.wall_1)
      return drawWall($this, c, a);
    if (a.bare_1)
      return Unit_instance;
    var tmp0_safe_receiver = a.ch_1;
    var tmp1_elvis_lhs = tmp0_safe_receiver == null ? null : tmp0_safe_receiver.groups_1;
    var gems = tmp1_elvis_lhs == null ? emptyList() : tmp1_elvis_lhs;
    if (a.need_1 === 0) {
      var inductionVariable = 0;
      if (inductionVariable <= 1)
        do {
          var side = inductionVariable;
          inductionVariable = inductionVariable + 1 | 0;
          var x = a.vertical_1 ? mx : side === 0 ? a.x0__1 - 1.0 : a.x1__1 + 1.0;
          var y = !a.vertical_1 ? my : side === 0 ? a.y0__1 - 1.0 : a.y1__1 + 1.0;
          c.sprite_gv0sud_k$('post_' + drawGate$colorAt(gems, a, side) + '_' + (ensureNotNull(a.ch_1).get_on_kntnrs_k$() ? 1 : 0), px($this, x), px($this, y));
          if (a.not_1) {
            turned($this, c, 'gemnot_' + a.ch_1.color_1 + '_1', x, y, 0.0, 0.8);
          }
        }
         while (inductionVariable <= 1);
    }
    if (a.not_1 ? a.open_1 > 0.05 : false) {
      var n = a.vertical_1 ? (a.y1__1 - a.y0__1 | 0) + 1 | 0 : (a.x1__1 - a.x0__1 | 0) + 1 | 0;
      if (a.vertical_1) {
        c.line_9t8458_k$(px($this, mx), px($this, a.y0__1 - 0.4), px($this, mx), px($this, a.y1__1 + 0.4), 7.0, Companion_getInstance_21().withAlpha_m188yu_k$(-14140326, 0.3));
      } else {
        c.line_9t8458_k$(px($this, a.x0__1 - 0.4), px($this, my), px($this, a.x1__1 + 0.4), px($this, my), 7.0, Companion_getInstance_21().withAlpha_m188yu_k$(-14140326, 0.3));
      }
      var inductionVariable_0 = 0;
      if (inductionVariable_0 <= 1)
        do {
          var pass = inductionVariable_0;
          inductionVariable_0 = inductionVariable_0 + 1 | 0;
          var tmp4_iterator = listOf_0([0, imul(n, 2) - 1 | 0]).iterator_jk1svi_k$();
          while (tmp4_iterator.hasNext_bitz1p_k$()) {
            var i = tmp4_iterator.next_20eer_k$();
            var u = (i + 0.5) / 2 - n / 2.0;
            var x_0 = a.vertical_1 ? mx : mx + u;
            var y_0 = a.vertical_1 ? my + u : my;
            var w = a.vertical_1 ? 0.0 : 0.17;
            var h = a.vertical_1 ? 0.17 : 0.0;
            c.line_9t8458_k$(px($this, x_0 - w), px($this, y_0 - h), px($this, x_0 + w), px($this, y_0 + h), pass === 0 ? 9.0 : 5.0, pass === 0 ? Companion_getInstance_21().withAlpha_m188yu_k$(-14140326, 0.75) : Companion_getInstance_21().colorOf_guk6u8_k$(ensureNotNull(a.ch_1).color_1));
          }
        }
         while (inductionVariable_0 <= 1);
    }
    var n_0 = a.vertical_1 ? (a.y1__1 - a.y0__1 | 0) + 1 | 0 : (a.x1__1 - a.x0__1 | 0) + 1 | 0;
    var k = a.open_1 * a.open_1 * (3 - 2 * a.open_1);
    c.save_fbe7h_k$();
    c.move_erq98h_k$(px($this, mx), px($this, my));
    if (!a.vertical_1) {
      c.turn_l73chh_k$(-90.0);
    }
    var half = imul(n_0, 48) / 2.0;
    c.save_fbe7h_k$();
    c.clip_p0aq2o_k$(-28.799999999999997, -half, 57.599999999999994, 2 * half);
    var shift = k * (half - 5);
    var inductionVariable_1 = 0;
    if (inductionVariable_1 <= 1)
      do {
        var side_0 = inductionVariable_1;
        inductionVariable_1 = inductionVariable_1 + 1 | 0;
        var sgn = side_0 === 0 ? -1.0 : 1.0;
        c.save_fbe7h_k$();
        c.clip_p0aq2o_k$(-28.799999999999997, side_0 === 0 ? -half - 200.0 : shift, 57.599999999999994, side_0 === 0 ? half + 201.0 - shift : 400.0);
        var inductionVariable_2 = 0;
        if (inductionVariable_2 < n_0)
          $l$loop: do {
            var i_0 = inductionVariable_2;
            inductionVariable_2 = inductionVariable_2 + 1 | 0;
            var y_1 = (i_0 - (n_0 - 1 | 0) / 2.0) * 48;
            if (y_1 * sgn < -25.0)
              continue $l$loop;
            c.save_fbe7h_k$();
            c.move_erq98h_k$(0.0, y_1 + sgn * shift);
            c.scale_ba85bu_k$(a.need_1 > 6 ? 1.4 : 1.0, 1.03);
            c.sprite_gv0sud_k$(a.need_1 > 0 ? 'door' : 'gate_' + drawGate$colorAt(gems, a, (i_0 + 0.5) / n_0), 0.0, 0.0);
            c.restore_a1ykhu_k$();
          }
           while (inductionVariable_2 < n_0);
        c.restore_a1ykhu_k$();
      }
       while (inductionVariable_1 <= 1);
    c.restore_a1ykhu_k$();
    c.restore_a1ykhu_k$();
    if (a.need_1 > 0) {
      if (a.open_1 < 0.05) {
        var inductionVariable_3 = 0;
        var last = a.need_1;
        if (inductionVariable_3 < last)
          do {
            var i_1 = inductionVariable_3;
            inductionVariable_3 = inductionVariable_3 + 1 | 0;
            var tmp8_container = socketAt($this, a, i_1);
            var x_1 = tmp8_container.component1_7eebsc_k$();
            var y_2 = tmp8_container.component2_7eebsb_k$();
            var on = i_1 < a.filled_1;
            var fresh = (on ? i_1 === (a.filled_1 - 1 | 0) : false) ? ($this.g_1.now_1 - a.filledAt_1 | 0) < 40 : false;
            turned($this, c, on ? 'socket_on' : 'socket_off', x_1, y_2, 0.0, (fresh ? 1.5 - ($this.g_1.now_1 - a.filledAt_1 | 0) / 80.0 : 1.0) * (a.need_1 > 6 ? 0.86 : 1.0));
          }
           while (inductionVariable_3 < last);
      }
    } else if (a.not_1) {
      if (a.open_1 < 0.05) {
        c.sprite_gv0sud_k$('gemnot_' + ensureNotNull(a.ch_1).color_1 + '_1', px($this, mx), px($this, my));
      }
    } else if ((gems.get_size_woubt6_k$() > 1 ? true : ensureNotNull(a.ch_1).sources_1.get_size_woubt6_k$() > 1) ? a.open_1 < 0.05 : false) {
      // Inline function 'kotlin.collections.ifEmpty' call
      var tmp;
      if (gems.isEmpty_y1axqb_k$()) {
        // Inline function 'com.davidsnake.game.journey.Scene.drawGate.<anonymous>' call
        // Inline function 'kotlin.collections.map' call
        var this_0 = ensureNotNull(a.ch_1).sources_1;
        // Inline function 'kotlin.collections.mapTo' call
        var destination = ArrayList_init_$Create$_0(collectionSizeOrDefault(this_0, 10));
        var tmp0_iterator = this_0.iterator_jk1svi_k$();
        while (tmp0_iterator.hasNext_bitz1p_k$()) {
          var item = tmp0_iterator.next_20eer_k$();
          // Inline function 'com.davidsnake.game.journey.Scene.drawGate.<anonymous>.<anonymous>' call
          var tmp$ret$0 = new Gem(a.ch_1.color_1, listOf(item));
          destination.add_utx5q5_k$(tmp$ret$0);
        }
        tmp = destination;
      } else {
        tmp = gems;
      }
      var all = tmp;
      var iterator = all.iterator_jk1svi_k$();
      var index = 0;
      $l$loop_0: while (iterator.hasNext_bitz1p_k$()) {
        var i_2 = index;
        index = index + 1 | 0;
        var gem = iterator.next_20eer_k$();
        var tmp_0 = i_2 - (all.get_size_woubt6_k$() - 1 | 0) / 2.0;
        // Inline function 'kotlin.math.min' call
        var b = (n_0 + 0.3) / all.get_size_woubt6_k$();
        var u_0 = tmp_0 * Math.min(0.8, b);
        var x_2 = px($this, a.vertical_1 ? mx : mx + u_0);
        var y_3 = px($this, a.vertical_1 ? my + u_0 : my);
        var tmp$ret$7;
        $l$block: {
          // Inline function 'kotlin.collections.firstOrNull' call
          var tmp0_iterator_0 = gem.of_1.iterator_jk1svi_k$();
          while (tmp0_iterator_0.hasNext_bitz1p_k$()) {
            var element = tmp0_iterator_0.next_20eer_k$();
            // Inline function 'com.davidsnake.game.journey.Scene.drawGate.<anonymous>' call
            var tmp_1;
            if (isInterface(element, Timed)) {
              tmp_1 = element.get_runs_wotxg1_k$();
            } else {
              tmp_1 = false;
            }
            if (tmp_1) {
              tmp$ret$7 = element;
              break $l$block;
            }
          }
          tmp$ret$7 = null;
        }
        var tmp_2 = tmp$ret$7;
        var src = (!(tmp_2 == null) ? isInterface(tmp_2, Timed) : false) ? tmp_2 : null;
        if (!(src == null) ? $this.g_1.get_stopped_twbk0s_k$() : false) {
          clock$default($this, c, src, x_2, y_3, 0.74);
          continue $l$loop_0;
        }
        c.sprite_gv0sud_k$('gem_' + gem.color_1 + '_' + (gem.get_on_kntnrs_k$() ? 1 : 0), x_2, y_3);
        if (!(src == null)) {
          bow($this, c, x_2, y_3, 16.5, 5.0, $this.g_1.left_wgzu6u_k$(src), -1);
        }
      }
    } else if (a.open_1 < 0.05) {
      c.sprite_gv0sud_k$('gem_' + ensureNotNull(a.ch_1).color_1 + '_0', px($this, mx), px($this, my));
    }
  }
  function drawWall($this, c, a) {
    var tmp$ret$1;
    $l$block: {
      // Inline function 'kotlin.collections.firstOrNull' call
      var tmp0_iterator = $this.g_1.laps_1.iterator_jk1svi_k$();
      while (tmp0_iterator.hasNext_bitz1p_k$()) {
        var element = tmp0_iterator.next_20eer_k$();
        // Inline function 'com.davidsnake.game.journey.Scene.drawWall.<anonymous>' call
        if (element.ch_1 === a.ch_1) {
          tmp$ret$1 = element;
          break $l$block;
        }
      }
      tmp$ret$1 = null;
    }
    var l = tmp$ret$1;
    var tmp;
    if (l == null) {
      tmp = 0;
    } else {
      // Inline function 'kotlin.math.min' call
      var tmp_0 = imul(l.done_1, 4);
      // Inline function 'kotlin.math.max' call
      var b = l.need_1;
      var b_0 = tmp_0 / Math.max(1, b) | 0;
      tmp = Math.min(3, b_0);
    }
    var crack = tmp;
    var gone = a.open_1;
    if (gone >= 1.0)
      return Unit_instance;
    var inductionVariable = a.y0__1;
    var last = a.y1__1;
    if (inductionVariable <= last)
      do {
        var y = inductionVariable;
        inductionVariable = inductionVariable + 1 | 0;
        var inductionVariable_0 = a.x0__1;
        var last_0 = a.x1__1;
        if (inductionVariable_0 <= last_0)
          $l$loop: do {
            var x = inductionVariable_0;
            inductionVariable_0 = inductionVariable_0 + 1 | 0;
            if (!seen$default($this, x, y))
              continue $l$loop;
            var late = ((imul(x, 7) + imul(y, 13) | 0) % 5 | 0) * 0.08;
            // Inline function 'kotlin.math.max' call
            // Inline function 'kotlin.math.min' call
            var b_1 = (gone - late) / 0.6;
            var b_2 = Math.min(1.0, b_1);
            var k = Math.max(0.0, b_2);
            c.alpha_laayra_k$(1 - k);
            turned($this, c, 'jericho' + crack, x, y + 0.7 * k * k, imul(((x + y | 0) % 3 | 0) - 1 | 0, 24) * k, 1.03 * (1 - 0.35 * k));
            c.alpha_laayra_k$(1.0);
          }
           while (!(x === last_0));
      }
       while (!(y === last));
  }
  function _get_shore__bfbzek(_this__u8e3s4, $this) {
    // Inline function 'kotlin.let' call
    // Inline function 'kotlin.collections.filter' call
    // Inline function 'kotlin.collections.filterTo' call
    var this_0 = _this__u8e3s4.cells_1;
    var destination = ArrayList_init_$Create$();
    var tmp0_iterator = this_0.iterator_jk1svi_k$();
    while (tmp0_iterator.hasNext_bitz1p_k$()) {
      var element = tmp0_iterator.next_20eer_k$();
      // Inline function 'com.davidsnake.game.journey.Scene.<get-shore>.<anonymous>' call
      if (_this__u8e3s4.k_1.get_wei43m_k$(element) === 0) {
        destination.add_utx5q5_k$(element);
      }
    }
    // Inline function 'kotlin.contracts.contract' call
    // Inline function 'com.davidsnake.game.journey.Scene.<get-shore>.<anonymous>' call
    // Inline function 'kotlin.collections.sumOf' call
    var sum = 0;
    var tmp0_iterator_0 = destination.iterator_jk1svi_k$();
    while (tmp0_iterator_0.hasNext_bitz1p_k$()) {
      var element_0 = tmp0_iterator_0.next_20eer_k$();
      var tmp = sum;
      // Inline function 'com.davidsnake.game.journey.Scene.<get-shore>.<anonymous>.<anonymous>' call
      sum = tmp + (element_0 % $this.g_1.map_1.w_1 | 0) | 0;
    }
    var tmp_0 = sum / destination.get_size_woubt6_k$();
    // Inline function 'kotlin.collections.sumOf' call
    var sum_0 = 0;
    var tmp0_iterator_1 = destination.iterator_jk1svi_k$();
    while (tmp0_iterator_1.hasNext_bitz1p_k$()) {
      var element_1 = tmp0_iterator_1.next_20eer_k$();
      var tmp_1 = sum_0;
      // Inline function 'com.davidsnake.game.journey.Scene.<get-shore>.<anonymous>.<anonymous>' call
      sum_0 = tmp_1 + (element_1 / $this.g_1.map_1.w_1 | 0) | 0;
    }
    var tmp$ret$6 = sum_0;
    return new Pair(tmp_0, tmp$ret$6 / destination.get_size_woubt6_k$());
  }
  function drawSea($this, c, s) {
    var open = s.openTo_gpo8ez_k$();
    var shut = s.closedTo_i2n4lj_k$();
    var inductionVariable = 0;
    if (inductionVariable <= 1)
      do {
        var pass = inductionVariable;
        inductionVariable = inductionVariable + 1 | 0;
        var tmp1_iterator = s.cells_1.iterator_jk1svi_k$();
        $l$loop: while (tmp1_iterator.hasNext_bitz1p_k$()) {
          var cell = tmp1_iterator.next_20eer_k$();
          var x = cell % $this.g_1.map_1.w_1 | 0;
          var y = cell / $this.g_1.map_1.w_1 | 0;
          if (!seen$default($this, x, y))
            continue $l$loop;
          var k = ensureNotNull(s.k_1.get_wei43m_k$(cell));
          var tmp;
          if (s.t_1 < 0) {
            tmp = 1.0;
          } else if (k > open) {
            // Inline function 'kotlin.math.min' call
            var b = k - open;
            tmp = Math.min(1.0, b);
          } else if (k < shut) {
            // Inline function 'kotlin.math.min' call
            var b_0 = shut - k;
            tmp = Math.min(1.0, b_0);
          } else {
            tmp = 0.0;
          }
          var wet = tmp;
          if (pass === 0) {
            if (wet >= 0.5) {
              turned($this, c, 'water' + (((numberToInt($this.clock_1 * 3) + imul(x, 2) | 0) + imul(y, 5) | 0) % 3 | 0), x, y, 0.0, 1.03);
            }
          } else {
            var tmp_0;
            if (s.t_1 >= 0) {
              var tmp_1;
              // Inline function 'kotlin.math.abs' call
              var x_0 = k - open;
              if (Math.abs(x_0) < 1.0) {
                tmp_1 = true;
              } else {
                // Inline function 'kotlin.math.abs' call
                var x_1 = k - shut;
                tmp_1 = Math.abs(x_1) < 1.0;
              }
              tmp_0 = tmp_1;
            } else {
              tmp_0 = false;
            }
            if (tmp_0) {
              turned($this, c, 'foam' + (((numberToInt($this.clock_1 * 9) + x | 0) + y | 0) % 3 | 0), x, y, 0.0, 1.6);
            }
          }
        }
      }
       while (inductionVariable <= 1);
  }
  function costume($this, x, y) {
    return $this.g_1.map_1.at_iibvv1_k$(x, y) === get_GAP() ? $this.g_1.onGap_1vhtvt_k$(x, y) : $this.g_1.map_1.zoneAt_6l0jg9_k$(x).onGround_1;
  }
  function drawSaul($this, c, a) {
    if (!(a.tower_1 == null))
      return Unit_instance;
    var age = $this.g_1.now_1 - a.born_1 | 0;
    var tmp = a.aim_1 + 90 | 0;
    var end = tmp + 170 | 0;
    // Inline function 'kotlin.math.min' call
    var b = age / 22.0;
    var pop = Math.min(1.0, b);
    // Inline function 'kotlin.math.max' call
    var b_0 = ((age - end | 0) + 24 | 0) / 24.0;
    var gone = Math.max(0.0, b_0);
    var size = (pop < 1.0 ? pop * (1.6 - 0.6 * pop) : 1.0) * (1 - gone);
    var x = a.lane_1.sx_1;
    var y = a.lane_1.sy_1;
    if (a.hitAt_1 >= 0)
      return dazed($this, c, x, y, a.lane_1.d_1, 1.0, costume($this, a.lane_1.sx_1, a.lane_1.sy_1), a.hitAt_1);
    var containsLower = a.aim_1;
    var tmp_0;
    if (age < (a.aim_1 + 90 | 0)) {
      tmp_0 = containsLower <= age;
    } else {
      tmp_0 = false;
    }
    king($this, c, x, y, a.lane_1.d_1, tmp_0, size, costume($this, a.lane_1.sx_1, a.lane_1.sy_1));
  }
  function dazed($this, c, x, y, d, size, wear, at) {
    var k = ($this.g_1.now_1 - at | 0) / 130.0;
    if (k > 1.0)
      return Unit_instance;
    c.save_fbe7h_k$();
    c.move_erq98h_k$(px($this, x), px($this, y));
    c.turn_l73chh_k$(720 * k * (2 - k));
    c.move_erq98h_k$(-px($this, x), -px($this, y));
    king($this, c, x, y, d, false, size * (k > 0.75 ? (1 - k) * 4 : 1.0), wear);
    c.restore_a1ykhu_k$();
    var inductionVariable = 0;
    if (inductionVariable <= 4)
      do {
        var i = inductionVariable;
        inductionVariable = inductionVariable + 1 | 0;
        // Inline function 'kotlin.let' call
        // Inline function 'kotlin.contracts.contract' call
        var a = $this.clock_1 * 5 + imul(i, 2) * get_PI() / 5;
        // Inline function 'kotlin.math.cos' call
        var tmp = x + Math.cos(a) * 0.75 * size;
        // Inline function 'kotlin.math.sin' call
        var tmp$ret$1 = Math.sin(a);
        turned($this, c, 'spark', tmp, y + tmp$ret$1 * 0.45 * size, 0.0, 1.5);
      }
       while (inductionVariable <= 4);
  }
  function drawAim($this, c, a) {
    var age = ($this.g_1.now_1 - a.born_1 | 0) - a.aim_1 | 0;
    if ((a.thrown_1 ? true : age < 0) ? true : a.hitAt_1 >= 0)
      return Unit_instance;
    var front = age / (0.45 * 90) * a.lane_1.len_1;
    var ux = dx(a.lane_1.d_1) * 0.17;
    var uy = dy(a.lane_1.d_1) * 0.17;
    var inductionVariable = 1;
    var last = a.lane_1.len_1;
    if (inductionVariable < last)
      $l$loop_0: do {
        var i = inductionVariable;
        inductionVariable = inductionVariable + 1 | 0;
        if (i > front)
          break $l$loop_0;
        var x = a.lane_1.sx_1 + imul(dx(a.lane_1.d_1), i) | 0;
        var y = a.lane_1.sy_1 + imul(dy(a.lane_1.d_1), i) | 0;
        if (!$this.g_1.isPath_ypu627_k$(x, y) ? true : !seen$default($this, x, y))
          continue $l$loop_0;
        // Inline function 'kotlin.math.min' call
        var b = (front - i) / 3;
        var k = Math.min(1.0, b);
        var inductionVariable_0 = 0;
        if (inductionVariable_0 <= 1)
          do {
            var pass = inductionVariable_0;
            inductionVariable_0 = inductionVariable_0 + 1 | 0;
            c.line_9t8458_k$(px($this, x - ux), px($this, y - uy), px($this, x + ux), px($this, y + uy), pass === 0 ? 7.0 : 3.5, pass === 0 ? Companion_getInstance_21().withAlpha_m188yu_k$(-14140326, 0.6 * k) : Companion_getInstance_21().withAlpha_m188yu_k$(16777215, 0.95 * k));
          }
           while (inductionVariable_0 <= 1);
      }
       while (inductionVariable < last);
  }
  function drawTower($this, c, a) {
    if (!seen($this, a.get_px_kntnqn_k$(), a.get_py_kntnqm_k$(), 2.0))
      return Unit_instance;
    var s = a.saul_1;
    var age = s == null ? -1 : $this.g_1.now_1 - s.born_1 | 0;
    var tmp;
    if (!(s == null)) {
      var containsLower = s.aim_1;
      var tmp_0;
      if (age < (s.aim_1 + 90 | 0)) {
        tmp_0 = containsLower <= age;
      } else {
        tmp_0 = false;
      }
      tmp = tmp_0;
    } else {
      tmp = false;
    }
    var aiming = tmp;
    if (!(a.skin_1 === '')) {
      var tmp_1;
      if (a.on_1) {
        // Inline function 'kotlin.math.min' call
        var b = ($this.g_1.now_1 - a.onAt_1 | 0) / 110.0;
        tmp_1 = Math.min(1.0, b);
      } else {
        tmp_1 = 0.0;
      }
      var k = tmp_1;
      var e = k * k;
      if (k >= 1.0)
        return Unit_instance;
      var tmp$ret$2;
      $l$block: {
        // Inline function 'kotlin.collections.firstOrNull' call
        var tmp0_iterator = $this.decor_1.iterator_jk1svi_k$();
        while (tmp0_iterator.hasNext_bitz1p_k$()) {
          var element = tmp0_iterator.next_20eer_k$();
          // Inline function 'com.davidsnake.game.journey.Scene.drawTower.<anonymous>' call
          if (element.sprite_1 === a.skin_1 + '_down') {
            tmp$ret$2 = element;
            break $l$block;
          }
        }
        tmp$ret$2 = null;
      }
      var lies = tmp$ret$2;
      c.save_fbe7h_k$();
      var tmp_2 = a.get_px_kntnqn_k$();
      var tmp1_elvis_lhs = lies == null ? null : lies.x_1;
      var tmp_3 = px($this, tmp_2 + ((tmp1_elvis_lhs == null ? a.get_px_kntnqn_k$() : tmp1_elvis_lhs) - a.get_px_kntnqn_k$()) * e);
      var tmp_4 = a.get_py_kntnqm_k$();
      var tmp3_elvis_lhs = lies == null ? null : lies.y_1;
      var tmp_5 = tmp_4 + ((tmp3_elvis_lhs == null ? a.get_py_kntnqm_k$() : tmp3_elvis_lhs) - a.get_py_kntnqm_k$()) * e;
      // Inline function 'kotlin.math.sin' call
      var x = k * get_PI();
      var tmp$ret$3 = Math.sin(x);
      c.move_erq98h_k$(tmp_3, px($this, tmp_5 - 0.7 * tmp$ret$3));
      if (!(lies == null)) {
        // Inline function 'kotlin.let' call
        // Inline function 'kotlin.contracts.contract' call
        var it = 1 + 1.2 * e;
        c.scale_ba85bu_k$(it, it);
      }
      var tmp_6 = $this.g_1.now_1 - a.hitAt_1 | 0;
      var r = tmp_6 / 150;
      var tmp_7;
      if (a.get_reels_ixwmls_k$() ? r < 1.0 : false) {
        // Inline function 'kotlin.math.sin' call
        var x_0 = r * 22;
        tmp_7 = Math.sin(x_0) * 13 * (1 - r);
      } else {
        tmp_7 = 0.0;
      }
      var reel = tmp_7;
      c.turn_l73chh_k$(imul(dx(a.dir_1), 88) * e + reel);
      c.sprite_gv0sud_k$(a.skin_1 + '_' + (aiming ? 1 : 0), 0.0, 0.0);
      var inductionVariable = 0;
      var last = a.hit_1;
      if (inductionVariable < last)
        do {
          var i = inductionVariable;
          inductionVariable = inductionVariable + 1 | 0;
          if (a.hits_1 > 1) {
            var inductionVariable_0 = -1;
            var last_0 = getProgressionLastElement(-1, 1, 2);
            if (inductionVariable_0 <= last_0)
              do {
                var side = inductionVariable_0;
                inductionVariable_0 = inductionVariable_0 + 2 | 0;
                var inductionVariable_1 = 0;
                if (inductionVariable_1 <= 1)
                  do {
                    var pass = inductionVariable_1;
                    inductionVariable_1 = inductionVariable_1 + 1 | 0;
                    var px_0 = (i % 2 | 0) === 0 ? -9.0 : 11.0;
                    var py = -30.0 + 13.0 * i;
                    c.line_9t8458_k$(px_0 - 7.0, py - 7.0 * side, px_0 + 7.0, py + 7.0 * side, pass === 0 ? 9.0 : 6.0, pass === 0 ? -14140326 : -599632);
                  }
                   while (inductionVariable_1 <= 1);
              }
               while (!(side === last_0));
          }
        }
         while (inductionVariable < last);
      c.restore_a1ykhu_k$();
      if (a.get_reels_ixwmls_k$() ? r < 1.0 : false) {
        var inductionVariable_2 = 0;
        if (inductionVariable_2 <= 4)
          do {
            var i_0 = inductionVariable_2;
            inductionVariable_2 = inductionVariable_2 + 1 | 0;
            // Inline function 'kotlin.let' call
            // Inline function 'kotlin.contracts.contract' call
            var w = $this.clock_1 * 6 + imul(i_0, 2) * get_PI() / 5;
            var tmp_8 = a.get_px_kntnqn_k$();
            // Inline function 'kotlin.math.cos' call
            var tmp_9 = tmp_8 + Math.cos(w) * 1.2;
            var tmp_10 = a.get_py_kntnqm_k$() - 1.2;
            // Inline function 'kotlin.math.sin' call
            var tmp$ret$7 = Math.sin(w);
            turned($this, c, 'spark', tmp_9, tmp_10 + tmp$ret$7 * 0.45, 0.0, 1.7);
          }
           while (inductionVariable_2 <= 4);
      }
      if (a.hits_1 > 1 ? !a.on_1 : false) {
        var inductionVariable_3 = 0;
        var last_1 = a.hits_1;
        if (inductionVariable_3 < last_1)
          do {
            var i_1 = inductionVariable_3;
            inductionVariable_3 = inductionVariable_3 + 1 | 0;
            var x_1 = a.get_px_kntnqn_k$() + (i_1 - (a.hits_1 - 1 | 0) / 2.0) * 0.62;
            // Inline function 'kotlin.math.max' call
            var a_0 = $this.g_1.camera_1.top_ar4hin_k$(1.0) + 0.6;
            var b_0 = a.get_py_kntnqm_k$() - 2.1;
            var y = Math.max(a_0, b_0);
            c.disc_bwbyhn_k$(px($this, x_1), px($this, y), 13.0, -14140326);
            c.disc_bwbyhn_k$(px($this, x_1), px($this, y), 10.5, i_1 < a.hit_1 ? -15844 : -7696484);
            turned($this, c, 'stone', x_1, y, 0.0, i_1 < a.hit_1 ? 1.1 : 0.75);
          }
           while (inductionVariable_3 < last_1);
      }
      return Unit_instance;
    }
    if ($this.g_1.now_1 < a.downUntil_1) {
      var since = 540 - (a.downUntil_1 - $this.g_1.now_1 | 0) | 0;
      // Inline function 'kotlin.math.min' call
      var b_1 = since / 40.0;
      var k_0 = Math.min(1.0, b_1);
      // Inline function 'kotlin.math.min' call
      var b_2 = (a.downUntil_1 - $this.g_1.now_1 | 0) / 40.0;
      var up = Math.min(1.0, b_2);
      c.save_fbe7h_k$();
      c.move_erq98h_k$(px($this, a.get_px_kntnqn_k$()), px($this, a.get_py_kntnqm_k$()));
      c.turn_l73chh_k$(360 * k_0 * (2 - k_0) + 90 * k_0 * up);
      c.move_erq98h_k$(-px($this, a.get_px_kntnqn_k$()), -px($this, a.get_py_kntnqm_k$()));
      king($this, c, a.get_px_kntnqn_k$(), a.get_py_kntnqm_k$(), a.dir_1, false, 1.5 * (0.8 + 0.2 * (1 - k_0 * up)), 'plain');
      c.restore_a1ykhu_k$();
      var inductionVariable_4 = 0;
      if (inductionVariable_4 <= 4)
        do {
          var i_2 = inductionVariable_4;
          inductionVariable_4 = inductionVariable_4 + 1 | 0;
          // Inline function 'kotlin.let' call
          // Inline function 'kotlin.contracts.contract' call
          var w_0 = $this.clock_1 * 5 + imul(i_2, 2) * get_PI() / 5;
          var tmp_11 = a.get_px_kntnqn_k$();
          // Inline function 'kotlin.math.cos' call
          var tmp_12 = tmp_11 + Math.cos(w_0) * 1.0;
          var tmp_13 = a.get_py_kntnqm_k$() - 0.3;
          // Inline function 'kotlin.math.sin' call
          var tmp$ret$13 = Math.sin(w_0);
          turned($this, c, 'spark', tmp_12, tmp_13 + tmp$ret$13 * 0.5, 0.0, 1.7);
        }
         while (inductionVariable_4 <= 4);
      return Unit_instance;
    }
    king($this, c, a.get_px_kntnqn_k$(), a.get_py_kntnqm_k$(), a.dir_1, aiming, 1.5, 'plain');
  }
  function king($this, c, x, y, d, aiming, size, wear) {
    if (size <= 0.02 ? true : !seen($this, x, y, 2.0))
      return Unit_instance;
    c.save_fbe7h_k$();
    c.move_erq98h_k$(px($this, x), px($this, y));
    c.turn_l73chh_k$(d * 90.0);
    c.scale_ba85bu_k$(size, size);
    c.sprite_gv0sud_k$('under_' + wear, 0.0, 0.0);
    if (aiming) {
      // Inline function 'kotlin.math.sin' call
      var x_0 = $this.clock_1 * 26;
      var tmp$ret$0 = Math.sin(x_0);
      c.sprite_gv0sud_k$('saul_throw', 0.0, tmp$ret$0 * 0.8);
    } else {
      c.sprite_gv0sud_k$('saul_steady', 0.0, 0.0);
    }
    c.sprite_gv0sud_k$('over_' + wear, 0.0, 0.0);
    c.restore_a1ykhu_k$();
  }
  function drawSpear($this, c, a, f) {
    var la = a.lane_1;
    var tmp = $this.g_1.now_1 + ($this.g_1.get_stopped_twbk0s_k$() ? 0.0 : f) - a.born_1;
    var at = tmp / 9;
    var x = la.sx_1 + dx(la.d_1) * at;
    var y = la.sy_1 + dy(la.d_1) * at;
    if (!seen$default($this, x, y))
      return Unit_instance;
    c.line_9t8458_k$(px($this, x - dx(la.d_1) * 0.5), px($this, y - dy(la.d_1) * 0.5), px($this, x - dx(la.d_1) * 1.9), px($this, y - dy(la.d_1) * 1.9), 3.0, 1442840575);
    turned$default($this, c, 'spear', x, y, la.d_1 * 90.0);
  }
  function drawBits($this, c) {
    var tmp0_iterator = $this.bits_1.iterator_jk1svi_k$();
    $l$loop: while (tmp0_iterator.hasNext_bitz1p_k$()) {
      var b = tmp0_iterator.next_20eer_k$();
      if (!seen$default($this, b.x_1, b.y_1))
        continue $l$loop;
      var k = 1 - ($this.clock_1 - b.born_1) / b.life_1;
      if (!(b.sprite_1 == null)) {
        // Inline function 'kotlin.math.min' call
        var b_0 = k * 2;
        var tmp$ret$0 = Math.min(1.0, b_0);
        c.alpha_laayra_k$(tmp$ret$0);
        turned($this, c, b.sprite_1, b.x_1, b.y_1, b.homing_1 ? 0.0 : ($this.clock_1 - b.born_1) * 300, b.size_1 * (b.homing_1 ? 1.4 : 1.0));
        c.alpha_laayra_k$(1.0);
      } else {
        c.disc_bwbyhn_k$(px($this, b.x_1), px($this, b.y_1), b.size_1 * (0.4 + 0.6 * k), Companion_getInstance_21().withAlpha_m188yu_k$(b.color_1, k * ((b.color_1 >>> 24 | 0) / 255.0)));
      }
    }
  }
  function Area(x0, y0, x1, y1) {
    this.x0__1 = x0;
    this.y0__1 = y0;
    this.x1__1 = x1;
    this.y1__1 = y1;
  }
  protoOf(Area).minus_eqvliq_k$ = function (o) {
    if (((o.x0__1 >= this.x1__1 ? true : o.x1__1 <= this.x0__1) ? true : o.y0__1 >= this.y1__1) ? true : o.y1__1 <= this.y0__1)
      return listOf(this);
    var r = ArrayList_init_$Create$();
    if (o.y0__1 > this.y0__1) {
      r.add_utx5q5_k$(new Area(this.x0__1, this.y0__1, this.x1__1, o.y0__1));
    }
    if (o.y1__1 < this.y1__1) {
      r.add_utx5q5_k$(new Area(this.x0__1, o.y1__1, this.x1__1, this.y1__1));
    }
    // Inline function 'kotlin.math.max' call
    var a = this.y0__1;
    var b = o.y0__1;
    var a_0 = Math.max(a, b);
    // Inline function 'kotlin.math.min' call
    var a_1 = this.y1__1;
    var b_0 = o.y1__1;
    var b_1 = Math.min(a_1, b_0);
    if (o.x0__1 > this.x0__1) {
      r.add_utx5q5_k$(new Area(this.x0__1, a_0, o.x0__1, b_1));
    }
    if (o.x1__1 < this.x1__1) {
      r.add_utx5q5_k$(new Area(o.x1__1, a_0, this.x1__1, b_1));
    }
    return r;
  };
  function cover($this, c, a, color) {
    var parts = listOf(a);
    var tmp0_iterator = $this.rooms_1.iterator_jk1svi_k$();
    while (tmp0_iterator.hasNext_bitz1p_k$()) {
      var r = tmp0_iterator.next_20eer_k$();
      // Inline function 'kotlin.collections.flatMap' call
      // Inline function 'kotlin.collections.flatMapTo' call
      var this_0 = parts;
      var destination = ArrayList_init_$Create$();
      var tmp0_iterator_0 = this_0.iterator_jk1svi_k$();
      while (tmp0_iterator_0.hasNext_bitz1p_k$()) {
        var element = tmp0_iterator_0.next_20eer_k$();
        // Inline function 'com.davidsnake.game.journey.Scene.cover.<anonymous>' call
        var list = element.minus_eqvliq_k$(r);
        addAll(destination, list);
      }
      parts = destination;
    }
    var o = (color >>> 24 | 0) === 255 ? 1.5 : 0.4;
    var tmp1_iterator = parts.iterator_jk1svi_k$();
    while (tmp1_iterator.hasNext_bitz1p_k$()) {
      var p = tmp1_iterator.next_20eer_k$();
      c.box_6fpasd_k$(px($this, p.x0__1) - o, px($this, p.y0__1) - o, (p.x1__1 - p.x0__1) * 48 + 2 * o, (p.y1__1 - p.y0__1) * 48 + 2 * o, color);
    }
  }
  function drawCover($this, c) {
    var at = $this.g_1.revealAt_1;
    if (at < -1 ? true : $this.rooms_1.isEmpty_y1axqb_k$())
      return Unit_instance;
    if (at < 0) {
      cover($this, c, new Area($this.l_1 - 1, $this.t_1 - 1, $this.l_1 + $this.g_1.viewW_1 + 1, $this.t_1 + $this.g_1.viewH_1 + 1), -14413025);
      return Unit_instance;
    }
    var tmp = $this.g_1.now_1 - at | 0;
    var r = imul(tmp, 5) / 1000.0 * 26 - 4;
    if (r > 60.0)
      return Unit_instance;
    var tmp0_elvis_lhs = firstOrNull($this.g_1.gates_1);
    var tmp_0;
    if (tmp0_elvis_lhs == null) {
      return Unit_instance;
    } else {
      tmp_0 = tmp0_elvis_lhs;
    }
    var gate = tmp_0;
    // Inline function 'kotlin.math.floor' call
    var x = $this.l_1;
    var tmp$ret$0 = Math.floor(x);
    var x0 = numberToInt(tmp$ret$0);
    // Inline function 'kotlin.math.floor' call
    var x_0 = $this.t_1;
    var tmp$ret$1 = Math.floor(x_0);
    var y0 = numberToInt(tmp$ret$1);
    var inductionVariable = y0;
    var last = (y0 + numberToInt($this.g_1.viewH_1) | 0) + 2 | 0;
    if (inductionVariable <= last)
      do {
        var y = inductionVariable;
        inductionVariable = inductionVariable + 1 | 0;
        var inductionVariable_0 = x0;
        var last_0 = (x0 + numberToInt($this.g_1.viewW_1) | 0) + 2 | 0;
        if (inductionVariable_0 <= last_0)
          $l$loop: do {
            var x_1 = inductionVariable_0;
            inductionVariable_0 = inductionVariable_0 + 1 | 0;
            var dx = x_1 - gate.x0__1 | 0;
            var dy = (y - gate.y0__1 | 0) - 1 | 0;
            // Inline function 'kotlin.math.min' call
            // Inline function 'kotlin.math.sqrt' call
            var x_2 = dx * dx + dy * dy;
            var b = (Math.sqrt(x_2) - r) / 3;
            var k = Math.min(1.0, b);
            if (k <= 0.0)
              continue $l$loop;
            cover($this, c, new Area(x_1 - 0.5, y - 0.5, x_1 + 0.5, y + 0.5), Companion_getInstance_21().withAlpha_m188yu_k$(-14413025, k));
          }
           while (!(x_1 === last_0));
      }
       while (!(y === last));
  }
  function drawIris($this, c, width, height, s, f) {
    var ms = 5 / 1000.0;
    var x = (lerp_0($this, $this.g_1.prevHeadX_1, $this.g_1.headX_1, f) - $this.l_1) * 48 * s;
    var y = (lerp_0($this, $this.g_1.prevHeadY_1, $this.g_1.headY_1, f) - $this.t_1) * 48 * s;
    // Inline function 'kotlin.math.hypot' call
    // Inline function 'kotlin.math.max' call
    var b = width - x;
    var x_0 = Math.max(x, b);
    // Inline function 'kotlin.math.max' call
    var b_0 = height - y;
    var y_0 = Math.max(y, b_0);
    var big = hypot(x_0, y_0) / 0.55;
    var tmp;
    if ($this.g_1.state_1.equals(State_FALLEN_getInstance())) {
      var left = (250 - ($this.g_1.now_1 - $this.g_1.fellAt_1 | 0) | 0) * ms;
      if (left > 0.5)
        return Unit_instance;
      // Inline function 'kotlin.math.max' call
      var b_1 = (left - 0.08) / 0.42;
      tmp = big * Math.max(0.0, b_1);
    } else {
      var since = ($this.g_1.now_1 - $this.g_1.upAt_1 | 0) * ms;
      if ($this.g_1.upAt_1 < 0 ? true : since > 0.5)
        return Unit_instance;
      tmp = big * since / 0.5;
    }
    var r = tmp;
    c.night$default_x0gdbm_k$(x, y, r, 1.0);
  }
  function drawTitle($this, c, width, height) {
    var tmp0_elvis_lhs = $this.titleZone_1;
    var tmp;
    if (tmp0_elvis_lhs == null) {
      return Unit_instance;
    } else {
      tmp = tmp0_elvis_lhs;
    }
    var z = tmp;
    var a = $this.clock_1 - $this.titleAt_1;
    if ((a < 0.0 ? true : a > 3.6) ? true : !($this.caption_1 == null) ? $this.g_1.looking_1 ? true : $this.clock_1 < $this.captionEnd_1 : false)
      return Unit_instance;
    // Inline function 'kotlin.math.min' call
    // Inline function 'kotlin.math.min' call
    var a_0 = a / 0.5;
    var b = (3.6 - a) / 0.8;
    var b_0 = Math.min(a_0, b);
    var k = Math.min(1.0, b_0);
    var size = height * 0.075;
    var text = $this.hebrew_1 ? z.titleHe_1 : z.titleEn_1;
    outlined($this, c, text, width * 0.36, height * 0.2, size, -1, k, 0);
  }
  function step$beneath(this$0, x, y) {
    return x - this$0.g_1.camera_1.left_7c74x_k$(1.0) < 6.6 ? y - this$0.g_1.camera_1.top_ar4hin_k$(1.0) < 1.9 : false;
  }
  function captions$_anonymous_$word_nikpns(s, i, or) {
    var tmp0_safe_receiver = getOrNull(s.args_1, i);
    var tmp1_safe_receiver = tmp0_safe_receiver == null ? null : replace(tmp0_safe_receiver, _Char___init__impl__6a9atx(95), _Char___init__impl__6a9atx(32));
    var tmp;
    if (tmp1_safe_receiver == null) {
      tmp = null;
    } else {
      // Inline function 'kotlin.text.trim' call
      tmp = toString_1(trim(isCharSequence(tmp1_safe_receiver) ? tmp1_safe_receiver : THROW_CCE()));
    }
    var tmp2_safe_receiver = tmp;
    var tmp_0;
    if (tmp2_safe_receiver == null) {
      tmp_0 = null;
    } else {
      // Inline function 'kotlin.text.ifEmpty' call
      var tmp_1;
      // Inline function 'kotlin.text.isEmpty' call
      if (charSequenceLength(tmp2_safe_receiver) === 0) {
        // Inline function 'com.davidsnake.game.journey.Scene.captions.<anonymous>$word.<anonymous>' call
        tmp_1 = null;
      } else {
        tmp_1 = tmp2_safe_receiver;
      }
      tmp_0 = tmp_1;
    }
    var tmp3_elvis_lhs = tmp_0;
    return tmp3_elvis_lhs == null ? or : tmp3_elvis_lhs;
  }
  function placeFor$hidden$under(x0, $mx, half, y0, $top, x, y, r) {
    return ((x > x0 + $mx - half - r ? x < x0 + $mx + half + r : false) ? y > y0 + $top - r : false) ? y < y0 + $top + 1.9 + r : false;
  }
  function placeFor$hidden(y0, x0, half, this$0, mx, top) {
    var n = 0.0;
    var inductionVariable = numberToInt(y0 + top);
    var last = numberToInt(y0 + top + 2);
    if (inductionVariable <= last)
      do {
        var y = inductionVariable;
        inductionVariable = inductionVariable + 1 | 0;
        var inductionVariable_0 = numberToInt(x0 + mx - half);
        var last_0 = numberToInt(x0 + mx + half);
        if (inductionVariable_0 <= last_0)
          do {
            var x = inductionVariable_0;
            inductionVariable_0 = inductionVariable_0 + 1 | 0;
            if ((this$0.g_1.map_1.inside_c6756s_k$(x, y) ? this$0.g_1.isPath_ypu627_k$(x, y) : false) ? placeFor$hidden$under(x0, mx, half, y0, top, x, y, 0.3) : false)
              n = n + (this$0.g_1.goalAt_ichqze_k$(x, y) >= 0 ? 1.0 : 2.0);
          }
           while (!(x === last_0));
      }
       while (!(y === last));
    var tmp2_iterator = this$0.g_1.gates_1.iterator_jk1svi_k$();
    while (tmp2_iterator.hasNext_bitz1p_k$()) {
      var t = tmp2_iterator.next_20eer_k$();
      if (placeFor$hidden$under(x0, mx, half, y0, top, (t.x0__1 + t.x1__1 | 0) / 2.0, (t.y0__1 + t.y1__1 | 0) / 2.0, 1.5))
        n = n + 4;
    }
    var tmp3_iterator = this$0.g_1.targets_1.iterator_jk1svi_k$();
    while (tmp3_iterator.hasNext_bitz1p_k$()) {
      var t_0 = tmp3_iterator.next_20eer_k$();
      if (placeFor$hidden$under(x0, mx, half, y0, top, t_0.get_midX_woqhcp_k$(), t_0.get_midY_woqhcq_k$(), 0.8))
        n = n + 4;
    }
    var tmp4_iterator = this$0.g_1.towers_1.iterator_jk1svi_k$();
    while (tmp4_iterator.hasNext_bitz1p_k$()) {
      var t_1 = tmp4_iterator.next_20eer_k$();
      if (placeFor$hidden$under(x0, mx, half, y0, top, t_1.get_px_kntnqn_k$(), t_1.get_py_kntnqm_k$(), 1.0))
        n = n + 4;
    }
    var tmp5_iterator = this$0.decor_1.iterator_jk1svi_k$();
    while (tmp5_iterator.hasNext_bitz1p_k$()) {
      var d = tmp5_iterator.next_20eer_k$();
      if (placeFor$hidden$under(x0, mx, half, y0, top, d.x_1, d.y_1, 0.8))
        n = n + 0.5;
    }
    return n;
  }
  function drawCount$icon($c, u, v, name, x, size) {
    $c.save_fbe7h_k$();
    $c.move_erq98h_k$(x * u, 40 * u);
    $c.scale_ba85bu_k$(0.95 * u * size, 0.95 * u * size);
    $c.alpha_laayra_k$(v);
    $c.sprite_gv0sud_k$(name, 0.0, 0.0);
    $c.alpha_laayra_k$(1.0);
    $c.restore_a1ykhu_k$();
  }
  function drawDavid$him(this$0, $c, x, y, deg, size) {
    turned(this$0, $c, 'david_edge', x._v, y._v, deg, size * 1.16);
    turned(this$0, $c, 'david', x._v, y._v, deg, size * 1.16);
  }
  function drawDavid$lies(wear, this$0, $c, x, y, deg, size) {
    if (!(wear === '')) {
      turned(this$0, $c, wear, x._v, y._v, deg, size * 1.16);
    }
    drawDavid$him(this$0, $c, x, y, deg, size);
  }
  function drawDecor$one(a, way, $c, this$0, name, x, y) {
    if (a === 0.0 ? way >= 1.0 : false) {
      $c.sprite_gv0sud_k$(name, px(this$0, x), px(this$0, y));
      return Unit_instance;
    }
    $c.save_fbe7h_k$();
    $c.move_erq98h_k$(px(this$0, x), px(this$0, y));
    if (way < 1.0) {
      var tmp;
      if (way < 0.0) {
        // Inline function 'kotlin.math.min' call
        // Inline function 'kotlin.math.max' call
        var b = Math.max(-1.0, way);
        tmp = Math.min(-0.15, b);
      } else {
        // Inline function 'kotlin.math.max' call
        tmp = Math.max(0.15, way);
      }
      $c.scale_ba85bu_k$(tmp, 1.0);
    }
    $c.turn_l73chh_k$(a % 360);
    $c.sprite_gv0sud_k$(name, 0.0, 0.0);
    $c.restore_a1ykhu_k$();
  }
  function drawWire$piece($c, this$0, a, b, pass, k0, k1, color) {
    if (k1 <= k0)
      return Unit_instance;
    var tmp = px(this$0, a.first_1 + (b.first_1 - a.first_1) * k0);
    var tmp_0 = px(this$0, a.second_1 + (b.second_1 - a.second_1) * k0);
    var tmp_1 = px(this$0, a.first_1 + (b.first_1 - a.first_1) * k1);
    var tmp_2 = px(this$0, a.second_1 + (b.second_1 - a.second_1) * k1);
    $c.line_9t8458_k$(tmp, tmp_0, tmp_1, tmp_2, pass === 0 ? 14.0 : pass === 1 ? 10.0 : 5.0, color);
  }
  function drawGate$colorAt(gems, $a, k) {
    return gems.isEmpty_y1axqb_k$() ? ensureNotNull($a.ch_1).color_1 : gems.get_c1px32_k$(coerceIn_0(numberToInt(k * gems.get_size_woubt6_k$()), 0, gems.get_size_woubt6_k$() - 1 | 0)).color_1;
  }
  function Scene$step$lambda(this$0) {
    return function (it) {
      return this$0.clock_1 - it.born_1 > it.life_1;
    };
  }
  function Scene$step$lambda_0(this$0) {
    return function (q) {
      var due = this$0.clock_1 >= q[0];
      var tmp;
      if (due) {
        this$0.g_1.camera_1.shake_1 = 0.9;
        var inductionVariable = 0;
        if (inductionVariable <= 4)
          do {
            var k = inductionVariable;
            inductionVariable = inductionVariable + 1 | 0;
            spray(this$0, lerp_0(this$0, q[1], q[3], k / 4.0), lerp_0(this$0, q[2], q[4], k / 4.0), 9, null, (k % 2 | 0) === 0 ? -1772289 : -1519456, 6.5, 0.8, 5.0, 9.0);
          }
           while (inductionVariable <= 4);
        wave$default(this$0, (q[1] + q[3]) / 2, (q[2] + q[4]) / 2, 16777215, 0.5, 0.5, 4.2, 9.0);
        tmp = Unit_instance;
      }
      return due;
    };
  }
  function Scene$step$lambda_1(this$0) {
    return function (f) {
      var done = this$0.clock_1 - f.born_1 > f.life_1;
      var tmp;
      if (done ? f.home_1 : false) {
        this$0.goldAt_1 = this$0.clock_1;
        tmp = Unit_instance;
      }
      return done;
    };
  }
  function Scene$drawSheep$lambda(this$0) {
    return function (it) {
      return this$0.clock_1 - it.first_1 > 9.0;
    };
  }
  function Scene(g) {
    Companion_getInstance_21();
    this.g_1 = g;
    this.earlier_1 = new Earlier();
    this.rng_1 = Random_0(7);
    this.bits_1 = ArrayList_init_$Create$();
    this.waves_1 = ArrayList_init_$Create$();
    this.flights_1 = ArrayList_init_$Create$();
    this.wires_1 = ArrayList_init_$Create$();
    this.decor_1 = ArrayList_init_$Create$();
    this.shades_1 = ArrayList_init_$Create$();
    this.clock_1 = 0.0;
    this.p_1 = new Float64Array(3);
    this.nightNow_1 = 0.0;
    this.titleZone_1 = null;
    this.titleAt_1 = -99.0;
    this.hebrew_1 = false;
    var tmp0_iterator = this.g_1.map_1.specs_1.iterator_jk1svi_k$();
    while (tmp0_iterator.hasNext_bitz1p_k$()) {
      var s = tmp0_iterator.next_20eer_k$();
      var tmp1_subject = s.kind_1;
      if (tmp1_subject === 'wire') {
        var tmp = this.g_1.channelOf_zdliwx_k$(s.zone_1, s.args_1.get_c1px32_k$(0));
        // Inline function 'kotlin.collections.map' call
        var this_0 = drop(s.args_1, 1);
        // Inline function 'kotlin.collections.mapTo' call
        var destination = ArrayList_init_$Create$_0(collectionSizeOrDefault(this_0, 10));
        var tmp0_iterator_0 = this_0.iterator_jk1svi_k$();
        while (tmp0_iterator_0.hasNext_bitz1p_k$()) {
          var item = tmp0_iterator_0.next_20eer_k$();
          // Inline function 'com.davidsnake.game.journey.Scene.<anonymous>' call
          var c = split(item, charArrayOf([_Char___init__impl__6a9atx(44)]));
          var tmp$ret$0 = new Pair(toDouble(c.get_c1px32_k$(0)) + s.zone_1.x0__1, toDouble(c.get_c1px32_k$(1)));
          destination.add_utx5q5_k$(tmp$ret$0);
        }
        this.wires_1.add_utx5q5_k$(new Wire(tmp, destination));
      } else if (tmp1_subject === 'decor') {
        var tmp_0 = s.args_1.get_c1px32_k$(0);
        var tmp_1 = toDouble(s.args_1.get_c1px32_k$(1)) + s.zone_1.x0__1;
        var tmp_2 = toDouble(s.args_1.get_c1px32_k$(2));
        var tmp_3 = numberToInt(s.num_9cuaqa_k$('frames', 1.0));
        var tmp_4 = numberToInt(s.num_9cuaqa_k$('ms', 140.0));
        var tmp_5 = s.num_9cuaqa_k$('sway', 0.0);
        var tmp_6 = s.num_9cuaqa_k$('drift', 0.0);
        var tmp_7 = s.num_9cuaqa_k$('spin', 0.0);
        var tmp_8 = s.has_5057c0_k$('top');
        var tmp_9 = s.has_5057c0_k$('flip');
        var tmp_10 = imul(this.decor_1.get_size_woubt6_k$(), 7);
        var tmp2_safe_receiver = s.opts_1.get_wei43m_k$('on');
        var tmp_11;
        if (tmp2_safe_receiver == null) {
          tmp_11 = null;
        } else {
          // Inline function 'kotlin.let' call
          // Inline function 'kotlin.contracts.contract' call
          // Inline function 'com.davidsnake.game.journey.Scene.<anonymous>' call
          tmp_11 = this.g_1.channelOf_zdliwx_k$(s.zone_1, tmp2_safe_receiver);
        }
        var tmp_12 = tmp_11;
        var tmp3_safe_receiver = s.opts_1.get_wei43m_k$('off');
        var tmp_13;
        if (tmp3_safe_receiver == null) {
          tmp_13 = null;
        } else {
          // Inline function 'kotlin.let' call
          // Inline function 'kotlin.contracts.contract' call
          // Inline function 'com.davidsnake.game.journey.Scene.<anonymous>' call
          tmp_13 = this.g_1.channelOf_zdliwx_k$(s.zone_1, tmp3_safe_receiver);
        }
        var tmp_14 = tmp_13;
        var tmp_15 = s.has_5057c0_k$('once');
        var tmp_16 = s.has_5057c0_k$('over');
        var tmp4_safe_receiver = s.opts_1.get_wei43m_k$('fall');
        var tmp5_safe_receiver = tmp4_safe_receiver == null ? null : split(tmp4_safe_receiver, charArrayOf([_Char___init__impl__6a9atx(44)]));
        var tmp_17;
        if (tmp5_safe_receiver == null) {
          tmp_17 = null;
        } else {
          // Inline function 'kotlin.collections.mapIndexed' call
          // Inline function 'kotlin.collections.mapIndexedTo' call
          var destination_0 = ArrayList_init_$Create$_0(collectionSizeOrDefault(tmp5_safe_receiver, 10));
          var index = 0;
          var tmp0_iterator_1 = tmp5_safe_receiver.iterator_jk1svi_k$();
          while (tmp0_iterator_1.hasNext_bitz1p_k$()) {
            var item_0 = tmp0_iterator_1.next_20eer_k$();
            // Inline function 'com.davidsnake.game.journey.Scene.<anonymous>' call
            var tmp1 = index;
            index = tmp1 + 1 | 0;
            var i = checkIndexOverflow(tmp1);
            var tmp$ret$7 = toDouble(item_0) + (((i % 2 | 0) === 0 ? i < 4 : false) ? s.zone_1.x0__1 : 0);
            destination_0.add_utx5q5_k$(tmp$ret$7);
          }
          tmp_17 = destination_0;
        }
        var tmp_18 = tmp_17;
        var tmp6_safe_receiver = s.opts_1.get_wei43m_k$('shade');
        var tmp_19 = tmp6_safe_receiver == null ? null : substringBefore(tmp6_safe_receiver, _Char___init__impl__6a9atx(44));
        var tmp7_safe_receiver = s.opts_1.get_wei43m_k$('shade');
        var tmp8_safe_receiver = tmp7_safe_receiver == null ? null : split(tmp7_safe_receiver, charArrayOf([_Char___init__impl__6a9atx(44)]));
        var tmp9_safe_receiver = tmp8_safe_receiver == null ? null : getOrNull(tmp8_safe_receiver, 1);
        var tmp10_elvis_lhs = tmp9_safe_receiver == null ? null : toDouble(tmp9_safe_receiver);
        var tmp_20 = tmp10_elvis_lhs == null ? 0.4 : tmp10_elvis_lhs;
        var tmp11_safe_receiver = s.opts_1.get_wei43m_k$('shade');
        var tmp12_safe_receiver = tmp11_safe_receiver == null ? null : split(tmp11_safe_receiver, charArrayOf([_Char___init__impl__6a9atx(44)]));
        var tmp13_safe_receiver = tmp12_safe_receiver == null ? null : getOrNull(tmp12_safe_receiver, 2);
        var tmp14_elvis_lhs = tmp13_safe_receiver == null ? null : toDouble(tmp13_safe_receiver);
        var tmp_21 = tmp14_elvis_lhs == null ? 0.7 : tmp14_elvis_lhs;
        var tmp_22 = s.num_9cuaqa_k$('shy', 0.0);
        var tmp15_safe_receiver = s.opts_1.get_wei43m_k$('sea');
        var tmp_23;
        if (tmp15_safe_receiver == null) {
          tmp_23 = null;
        } else {
          // Inline function 'kotlin.let' call
          // Inline function 'kotlin.contracts.contract' call
          // Inline function 'com.davidsnake.game.journey.Scene.<anonymous>' call
          // Inline function 'kotlin.let' call
          // Inline function 'kotlin.contracts.contract' call
          // Inline function 'com.davidsnake.game.journey.Scene.<anonymous>.<anonymous>' call
          var ch = this.g_1.channelOf_zdliwx_k$(s.zone_1, tmp15_safe_receiver);
          var tmp$ret$11;
          $l$block: {
            // Inline function 'kotlin.collections.firstOrNull' call
            var tmp0_iterator_2 = this.g_1.seas_1.iterator_jk1svi_k$();
            while (tmp0_iterator_2.hasNext_bitz1p_k$()) {
              var element = tmp0_iterator_2.next_20eer_k$();
              // Inline function 'com.davidsnake.game.journey.Scene.<anonymous>.<anonymous>.<anonymous>' call
              if (element.ch_1 === ch) {
                tmp$ret$11 = element;
                break $l$block;
              }
            }
            tmp$ret$11 = null;
          }
          tmp_23 = tmp$ret$11;
        }
        this.decor_1.add_utx5q5_k$(new Decor(tmp_0, tmp_1, tmp_2, tmp_3, tmp_4, tmp_5, tmp_6, tmp_7, tmp_8, tmp_9, tmp_10, tmp_12, tmp_14, tmp_15, tmp_16, tmp_18, tmp_19, tmp_20, tmp_21, tmp_22, tmp_23));
      }
    }
    var tmp16_iterator = this.g_1.darks_1.iterator_jk1svi_k$();
    while (tmp16_iterator.hasNext_bitz1p_k$()) {
      var d = tmp16_iterator.next_20eer_k$();
      this.shades_1.add_utx5q5_k$(new Shade(this, d));
    }
    this.l_1 = 0.0;
    this.t_1 = 0.0;
    var tmp_24 = this;
    // Inline function 'kotlin.also' call
    var this_1 = HashMap_init_$Create$();
    // Inline function 'kotlin.contracts.contract' call
    // Inline function 'com.davidsnake.game.journey.Scene.captions.<anonymous>' call
    var tmp0_iterator_3 = this.g_1.map_1.specs_1.iterator_jk1svi_k$();
    while (tmp0_iterator_3.hasNext_bitz1p_k$()) {
      var s_0 = tmp0_iterator_3.next_20eer_k$();
      if (s_0.kind_1 === 'caption') {
        // Inline function 'kotlin.collections.set' call
        var key = s_0.zone_1.name_1 + '/' + s_0.args_1.get_c1px32_k$(0);
        var tmp_25 = captions$_anonymous_$word_nikpns(s_0, 1, '');
        var tmp_26 = captions$_anonymous_$word_nikpns(s_0, 2, '');
        var tmp_27 = captions$_anonymous_$word_nikpns(s_0, 3, captions$_anonymous_$word_nikpns(s_0, 1, ''));
        var tmp_28 = captions$_anonymous_$word_nikpns(s_0, 4, captions$_anonymous_$word_nikpns(s_0, 2, ''));
        var tmp1_safe_receiver = s_0.opts_1.get_wei43m_k$('at');
        var tmp2_safe_receiver_0 = tmp1_safe_receiver == null ? null : split(tmp1_safe_receiver, charArrayOf([_Char___init__impl__6a9atx(44)]));
        var tmp_29;
        if (tmp2_safe_receiver_0 == null) {
          tmp_29 = null;
        } else {
          // Inline function 'kotlin.let' call
          // Inline function 'kotlin.contracts.contract' call
          // Inline function 'com.davidsnake.game.journey.Scene.captions.<anonymous>.<anonymous>' call
          tmp_29 = new Pair(toDouble(tmp2_safe_receiver_0.get_c1px32_k$(0)) / this.g_1.viewW_1, toDouble(tmp2_safe_receiver_0.get_c1px32_k$(1)) / this.g_1.viewH_1);
        }
        var value = new Caption(tmp_25, tmp_26, tmp_27, tmp_28, tmp_29);
        this_1.put_4fpzoq_k$(key, value);
      }
    }
    tmp_24.captions_1 = this_1;
    this.caption_1 = null;
    this.captionAt_1 = -99.0;
    this.captionEnd_1 = -99.0;
    this.looks_1 = 0;
    this.titlePlace_1 = null;
    this.goldAt_1 = -99.0;
    var tmp_30 = this;
    var tmp_31 = this.g_1.harps_1.get_size_woubt6_k$();
    var tmp$ret$20;
    $l$block_0: {
      // Inline function 'kotlin.collections.firstOrNull' call
      var tmp0_iterator_4 = this.g_1.gates_1.iterator_jk1svi_k$();
      while (tmp0_iterator_4.hasNext_bitz1p_k$()) {
        var element_0 = tmp0_iterator_4.next_20eer_k$();
        // Inline function 'com.davidsnake.game.journey.Scene.harpsInAll.<anonymous>' call
        if (element_0.need_1 > 0) {
          tmp$ret$20 = element_0;
          break $l$block_0;
        }
      }
      tmp$ret$20 = null;
    }
    var tmp0_safe_receiver = tmp$ret$20;
    var tmp1_elvis_lhs = tmp0_safe_receiver == null ? null : tmp0_safe_receiver.need_1;
    var tmp_32 = tmp1_elvis_lhs == null ? 0 : tmp1_elvis_lhs;
    var tmp_33;
    var tmp_34;
    if (!(this.g_1.harpRoom_1 == null)) {
      tmp_34 = true;
    } else {
      var tmp$ret$21;
      $l$block_2: {
        // Inline function 'kotlin.collections.any' call
        var this_2 = this.g_1.map_1.specs_1;
        var tmp_35;
        if (isInterface(this_2, Collection)) {
          tmp_35 = this_2.isEmpty_y1axqb_k$();
        } else {
          tmp_35 = false;
        }
        if (tmp_35) {
          tmp$ret$21 = false;
          break $l$block_2;
        }
        var tmp0_iterator_5 = this_2.iterator_jk1svi_k$();
        while (tmp0_iterator_5.hasNext_bitz1p_k$()) {
          var element_1 = tmp0_iterator_5.next_20eer_k$();
          // Inline function 'com.davidsnake.game.journey.Scene.harpsInAll.<anonymous>' call
          if (element_1.kind_1 === 'harproom') {
            tmp$ret$21 = true;
            break $l$block_2;
          }
        }
        tmp$ret$21 = false;
      }
      tmp_34 = tmp$ret$21;
    }
    if (tmp_34) {
      tmp_33 = 1;
    } else {
      tmp_33 = 0;
    }
    tmp_30.harpsInAll_1 = tmp_31 + imul(tmp_32, tmp_33) | 0;
    this.countNow_1 = 1.0;
    this.pins_1 = HashMap_init_$Create$();
    var tmp_36 = this;
    // Inline function 'kotlin.collections.filter' call
    // Inline function 'kotlin.collections.groupBy' call
    // Inline function 'kotlin.collections.groupByTo' call
    var this_3 = this.g_1.stars_1;
    var destination_1 = LinkedHashMap_init_$Create$();
    var tmp0_iterator_6 = this_3.iterator_jk1svi_k$();
    while (tmp0_iterator_6.hasNext_bitz1p_k$()) {
      var element_2 = tmp0_iterator_6.next_20eer_k$();
      // Inline function 'com.davidsnake.game.journey.Scene.sixes.<anonymous>' call
      var key_0 = element_2.ch_1;
      // Inline function 'kotlin.collections.getOrPut' call
      var value_0 = destination_1.get_wei43m_k$(key_0);
      var tmp_37;
      if (value_0 == null) {
        // Inline function 'kotlin.collections.groupByTo.<anonymous>' call
        var answer = ArrayList_init_$Create$();
        destination_1.put_4fpzoq_k$(key_0, answer);
        tmp_37 = answer;
      } else {
        tmp_37 = value_0;
      }
      var list = tmp_37;
      list.add_utx5q5_k$(element_2);
    }
    // Inline function 'kotlin.collections.filterTo' call
    var this_4 = destination_1.get_values_ksazhn_k$();
    var destination_2 = ArrayList_init_$Create$();
    var tmp0_iterator_7 = this_4.iterator_jk1svi_k$();
    while (tmp0_iterator_7.hasNext_bitz1p_k$()) {
      var element_3 = tmp0_iterator_7.next_20eer_k$();
      // Inline function 'com.davidsnake.game.journey.Scene.sixes.<anonymous>' call
      if (element_3.get_size_woubt6_k$() === 6) {
        destination_2.add_utx5q5_k$(element_3);
      }
    }
    tmp_36.sixes_1 = destination_2;
    var tmp_38 = this;
    // Inline function 'kotlin.collections.mapNotNull' call
    // Inline function 'kotlin.collections.filter' call
    // Inline function 'kotlin.collections.filterTo' call
    var this_5 = this.decor_1;
    var destination_3 = ArrayList_init_$Create$();
    var tmp0_iterator_8 = this_5.iterator_jk1svi_k$();
    while (tmp0_iterator_8.hasNext_bitz1p_k$()) {
      var element_4 = tmp0_iterator_8.next_20eer_k$();
      // Inline function 'com.davidsnake.game.journey.Scene.falling.<anonymous>' call
      if (!(element_4.fall_1 == null)) {
        destination_3.add_utx5q5_k$(element_4);
      }
    }
    // Inline function 'kotlin.collections.mapNotNullTo' call
    var destination_4 = ArrayList_init_$Create$();
    // Inline function 'kotlin.collections.forEach' call
    var tmp0_iterator_9 = destination_3.iterator_jk1svi_k$();
    while (tmp0_iterator_9.hasNext_bitz1p_k$()) {
      var element_5 = tmp0_iterator_9.next_20eer_k$();
      // Inline function 'kotlin.collections.mapNotNullTo.<anonymous>' call
      // Inline function 'com.davidsnake.game.journey.Scene.falling.<anonymous>' call
      var tmp0_safe_receiver_0 = element_5.off_1;
      if (tmp0_safe_receiver_0 == null)
        null;
      else {
        // Inline function 'kotlin.let' call
        // Inline function 'kotlin.contracts.contract' call
        destination_4.add_utx5q5_k$(tmp0_safe_receiver_0);
      }
    }
    tmp_38.falling_1 = toSet(destination_4);
    this.thuds_1 = ArrayList_init_$Create$();
    var tmp_39 = this;
    // Inline function 'kotlin.collections.associateBy' call
    // Inline function 'kotlin.collections.filter' call
    // Inline function 'kotlin.collections.filterTo' call
    var this_6 = this.g_1.gates_1;
    var destination_5 = ArrayList_init_$Create$();
    var tmp0_iterator_10 = this_6.iterator_jk1svi_k$();
    while (tmp0_iterator_10.hasNext_bitz1p_k$()) {
      var element_6 = tmp0_iterator_10.next_20eer_k$();
      // Inline function 'com.davidsnake.game.journey.Scene.curtains.<anonymous>' call
      if ((element_6.bare_1 ? !element_6.not_1 : false) ? !(element_6.ch_1 == null) : false) {
        destination_5.add_utx5q5_k$(element_6);
      }
    }
    var capacity = coerceAtLeast(mapCapacity(collectionSizeOrDefault(destination_5, 10)), 16);
    // Inline function 'kotlin.collections.associateByTo' call
    var destination_6 = LinkedHashMap_init_$Create$_0(capacity);
    var tmp0_iterator_11 = destination_5.iterator_jk1svi_k$();
    while (tmp0_iterator_11.hasNext_bitz1p_k$()) {
      var element_7 = tmp0_iterator_11.next_20eer_k$();
      // Inline function 'com.davidsnake.game.journey.Scene.curtains.<anonymous>' call
      var tmp$ret$41 = ensureNotNull(element_7.ch_1);
      destination_6.put_4fpzoq_k$(tmp$ret$41, element_7);
    }
    tmp_39.curtains_1 = destination_6;
    this.began_1 = HashMap_init_$Create$();
    var tmp_40 = this;
    // Inline function 'kotlin.collections.mapNotNull' call
    // Inline function 'kotlin.collections.filter' call
    // Inline function 'kotlin.collections.filterTo' call
    var this_7 = this.decor_1;
    var destination_7 = ArrayList_init_$Create$();
    var tmp0_iterator_12 = this_7.iterator_jk1svi_k$();
    while (tmp0_iterator_12.hasNext_bitz1p_k$()) {
      var element_8 = tmp0_iterator_12.next_20eer_k$();
      // Inline function 'com.davidsnake.game.journey.Scene.brought.<anonymous>' call
      if (element_8.frames_1 > 1) {
        destination_7.add_utx5q5_k$(element_8);
      }
    }
    // Inline function 'kotlin.collections.mapNotNullTo' call
    var destination_8 = ArrayList_init_$Create$();
    // Inline function 'kotlin.collections.forEach' call
    var tmp0_iterator_13 = destination_7.iterator_jk1svi_k$();
    while (tmp0_iterator_13.hasNext_bitz1p_k$()) {
      var element_9 = tmp0_iterator_13.next_20eer_k$();
      // Inline function 'kotlin.collections.mapNotNullTo.<anonymous>' call
      // Inline function 'com.davidsnake.game.journey.Scene.brought.<anonymous>' call
      var tmp0_safe_receiver_1 = element_9.on_1;
      if (tmp0_safe_receiver_1 == null)
        null;
      else {
        // Inline function 'kotlin.let' call
        // Inline function 'kotlin.contracts.contract' call
        destination_8.add_utx5q5_k$(tmp0_safe_receiver_1);
      }
    }
    tmp_40.brought_1 = distinct(destination_8);
    var tmp_41 = this;
    // Inline function 'kotlin.collections.flatMap' call
    // Inline function 'kotlin.collections.flatMapTo' call
    var this_8 = this.g_1.seas_1;
    var destination_9 = ArrayList_init_$Create$();
    var tmp0_iterator_14 = this_8.iterator_jk1svi_k$();
    while (tmp0_iterator_14.hasNext_bitz1p_k$()) {
      var element_10 = tmp0_iterator_14.next_20eer_k$();
      // Inline function 'com.davidsnake.game.journey.Scene.seaOf.<anonymous>' call
      // Inline function 'kotlin.collections.map' call
      // Inline function 'kotlin.collections.filterIsInstance' call
      // Inline function 'kotlin.collections.filterIsInstanceTo' call
      var this_9 = element_10.ch_1.sources_1;
      var destination_10 = ArrayList_init_$Create$();
      var tmp0_iterator_15 = this_9.iterator_jk1svi_k$();
      while (tmp0_iterator_15.hasNext_bitz1p_k$()) {
        var element_11 = tmp0_iterator_15.next_20eer_k$();
        if (element_11 instanceof Button) {
          destination_10.add_utx5q5_k$(element_11);
        }
      }
      // Inline function 'kotlin.collections.mapTo' call
      var destination_11 = ArrayList_init_$Create$_0(collectionSizeOrDefault(destination_10, 10));
      var tmp0_iterator_16 = destination_10.iterator_jk1svi_k$();
      while (tmp0_iterator_16.hasNext_bitz1p_k$()) {
        var item_1 = tmp0_iterator_16.next_20eer_k$();
        // Inline function 'com.davidsnake.game.journey.Scene.seaOf.<anonymous>.<anonymous>' call
        var tmp$ret$53 = to(item_1, element_10);
        destination_11.add_utx5q5_k$(tmp$ret$53);
      }
      var list_0 = destination_11;
      addAll(destination_9, list_0);
    }
    tmp_41.seaOf_1 = toMap(destination_9);
    var tmp_42 = this;
    // Inline function 'kotlin.collections.map' call
    // Inline function 'kotlin.collections.filter' call
    // Inline function 'kotlin.collections.filterTo' call
    var this_10 = this.g_1.map_1.specs_1;
    var destination_12 = ArrayList_init_$Create$();
    var tmp0_iterator_17 = this_10.iterator_jk1svi_k$();
    while (tmp0_iterator_17.hasNext_bitz1p_k$()) {
      var element_12 = tmp0_iterator_17.next_20eer_k$();
      // Inline function 'com.davidsnake.game.journey.Scene.rooms.<anonymous>' call
      if (element_12.kind_1 === 'lit') {
        destination_12.add_utx5q5_k$(element_12);
      }
    }
    // Inline function 'kotlin.collections.mapTo' call
    var destination_13 = ArrayList_init_$Create$_0(collectionSizeOrDefault(destination_12, 10));
    var tmp0_iterator_18 = destination_12.iterator_jk1svi_k$();
    while (tmp0_iterator_18.hasNext_bitz1p_k$()) {
      var item_2 = tmp0_iterator_18.next_20eer_k$();
      // Inline function 'com.davidsnake.game.journey.Scene.rooms.<anonymous>' call
      var tmp$ret$62 = new Area(toDouble(item_2.args_1.get_c1px32_k$(0)) + item_2.zone_1.x0__1, toDouble(item_2.args_1.get_c1px32_k$(1)), toDouble(item_2.args_1.get_c1px32_k$(2)) + item_2.zone_1.x0__1, toDouble(item_2.args_1.get_c1px32_k$(3)));
      destination_13.add_utx5q5_k$(tmp$ret$62);
    }
    tmp_42.rooms_1 = destination_13;
  }
  protoOf(Scene).happened_hoadm6_k$ = function (e) {
    switch (e.kind_1) {
      case 'harp':
        spray$default(this, e.x_1, e.y_1, 8, null, Companion_getInstance_21().colorOf_guk6u8_k$('gold'), 4.0, 0.45);
        var tmp$ret$1;
        $l$block: {
          // Inline function 'kotlin.collections.firstOrNull' call
          var tmp0_iterator = this.g_1.gates_1.iterator_jk1svi_k$();
          while (tmp0_iterator.hasNext_bitz1p_k$()) {
            var element = tmp0_iterator.next_20eer_k$();
            // Inline function 'com.davidsnake.game.journey.Scene.happened.<anonymous>' call
            if (element.need_1 > 0 ? !element.latched_1 : false) {
              tmp$ret$1 = element;
              break $l$block;
            }
          }
          tmp$ret$1 = null;
        }

        var gate = tmp$ret$1;
        if ((!(gate == null) ? this.g_1.distance_jqckuj_k$((gate.x0__1 + gate.x1__1 | 0) / 2.0, (gate.y0__1 + gate.y1__1 | 0) / 2.0) < 30.0 : false) ? e.n_1 <= gate.need_1 : false) {
          var tmp1_container = socketAt(this, gate, e.n_1 - 1 | 0);
          var sx = tmp1_container.component1_7eebsc_k$();
          var sy = tmp1_container.component2_7eebsb_k$();
          this.bits_1.add_utx5q5_k$(new Bit(e.x_1, e.y_1, 0.0, 0.0, this.clock_1, 0.24, 'spark', 0, 1.0, 0.0, sx, sy, true));
        }

        break;
      case 'noteBank':
        this.flights_1.add_utx5q5_k$(new Flight(e.x_1 - this.g_1.camera_1.x_1, e.y_1 - this.g_1.camera_1.y_1, 3.68, 0.83, this.clock_1 + 0.25 + 0.05 * e.n_1, 0.55, true));
        break;
      case 'bank':
        spray$default(this, e.x_1, e.y_1, 16, 'spark', 0, 5.0, 0.8);
        wave$default(this, e.x_1, e.y_1, Companion_getInstance_21().colorOf_guk6u8_k$('gold'), 0.6, 0.4, 3.2, 9.0);
        break;
      case 'over':
        break;
      case 'socket':
        break;
      case 'noteLost':
        spray$default(this, e.x_1, e.y_1, 1, 'note_small', 0, 5.0, 0.9);
        break;
      case 'hurt':
        spray$default(this, e.x_1, e.y_1, 7, null, -2081743, 5.0, 0.4);
        this.g_1.camera_1.shake_1 = 0.35;
        break;
      case 'fall':
        spray$default(this, e.x_1, e.y_1, 14, null, -2081743, 6.0, 0.6);
        this.g_1.camera_1.shake_1 = 0.5;
        break;
      case 'up':
        var tmp = this;
        var tmp_0;
        var tmp$ret$2;
        $l$block_1: {
          // Inline function 'kotlin.collections.any' call
          var this_0 = this.g_1.darks_1;
          var tmp_1;
          if (isInterface(this_0, Collection)) {
            tmp_1 = this_0.isEmpty_y1axqb_k$();
          } else {
            tmp_1 = false;
          }
          if (tmp_1) {
            tmp$ret$2 = false;
            break $l$block_1;
          }
          var tmp0_iterator_0 = this_0.iterator_jk1svi_k$();
          while (tmp0_iterator_0.hasNext_bitz1p_k$()) {
            var element_0 = tmp0_iterator_0.next_20eer_k$();
            // Inline function 'com.davidsnake.game.journey.Scene.happened.<anonymous>' call
            if (element_0.has_mybgva_k$(e.x_1, e.y_1)) {
              tmp$ret$2 = true;
              break $l$block_1;
            }
          }
          tmp$ret$2 = false;
        }

        if (tmp$ret$2) {
          tmp_0 = 1.0;
        } else {
          tmp_0 = 0.0;
        }

        tmp.nightNow_1 = tmp_0;
        var tmp_2 = this;
        // Inline function 'kotlin.math.min' call

        var a = this.captionEnd_1;
        var b = this.clock_1;
        tmp_2.captionEnd_1 = Math.min(a, b);
        var inductionVariable = 0;
        var last = e.n_1;
        if (inductionVariable < last)
          do {
            var i = inductionVariable;
            inductionVariable = inductionVariable + 1 | 0;
            this.flights_1.add_utx5q5_k$(new Flight(3.68, 0.83, e.x_1 - this.g_1.camera_1.x_1, e.y_1 - this.g_1.camera_1.y_1, this.clock_1 + 0.45 + 0.05 * i, 0.5, false));
          }
           while (inductionVariable < last);
        break;
      case 'cut':
        spray$default(this, e.x_1, e.y_1, 10, null, -2081743, 5.0, 0.4);
        wave$default(this, e.x_1, e.y_1, 14695473, 0.5, 0.2, 1.7, 8.0);
        this.g_1.camera_1.shake_1 = 0.4;
        break;
      case 'bump':
        spray$default(this, e.x_1, e.y_1, 11, 'spark', 0, 6.5, 0.7, 1.5);
        spray$default(this, e.x_1, e.y_1, 12, null, -285212673, 5.0, 0.35, 8.0);
        this.g_1.camera_1.shake_1 = 0.7;
        break;
      case 'kept':
        var tmp3_iterator = pegsOf(this, e.x_1, e.y_1).iterator_jk1svi_k$();
        while (tmp3_iterator.hasNext_bitz1p_k$()) {
          var tmp4_loop_parameter = tmp3_iterator.next_20eer_k$();
          var x = tmp4_loop_parameter.component1_7eebsc_k$();
          var y = tmp4_loop_parameter.component2_7eebsb_k$();
          spray$default(this, x, y, 7, 'spark', 0, 3.2, 0.55);
          wave$default(this, x, y, Companion_getInstance_21().colorOf_guk6u8_k$('gold'), 0.45, 0.15, 0.9, 7.0);
        }

        break;
      case 'passed':
        var tmp_3 = Companion_getInstance_21();
        // Inline function 'kotlin.text.trimEnd' call

        var this_1 = e.tag_1;
        var tmp$ret$6;
        $l$block_2: {
          // Inline function 'kotlin.text.trimEnd' call
          var this_2 = isCharSequence(this_1) ? this_1 : THROW_CCE();
          var inductionVariable_0 = charSequenceLength(this_2) - 1 | 0;
          if (0 <= inductionVariable_0)
            do {
              var index = inductionVariable_0;
              inductionVariable_0 = inductionVariable_0 + -1 | 0;
              // Inline function 'com.davidsnake.game.journey.Scene.happened.<anonymous>' call
              var it = charSequenceGet(this_2, index);
              if (!isDigit(it)) {
                tmp$ret$6 = charSequenceSubSequence(this_2, 0, index + 1 | 0);
                break $l$block_2;
              }
            }
             while (0 <= inductionVariable_0);
          tmp$ret$6 = '';
        }

        var tmp$ret$7 = toString_1(tmp$ret$6);
        spray$default(this, e.x_1, e.y_1, 12, 'spark', tmp_3.colorOf_guk6u8_k$(tmp$ret$7), 4.0, 0.6);
        break;
      case 'buttonUp':
        spray$default(this, e.x_1, e.y_1, 5, null, -1996488705, 2.5, 0.3);
        break;
      case 'button':
        var tmp_4 = Companion_getInstance_21();
        // Inline function 'kotlin.text.trimEnd' call

        var this_3 = e.tag_1;
        var tmp$ret$9;
        $l$block_3: {
          // Inline function 'kotlin.text.trimEnd' call
          var this_4 = isCharSequence(this_3) ? this_3 : THROW_CCE();
          var inductionVariable_1 = charSequenceLength(this_4) - 1 | 0;
          if (0 <= inductionVariable_1)
            do {
              var index_0 = inductionVariable_1;
              inductionVariable_1 = inductionVariable_1 + -1 | 0;
              // Inline function 'com.davidsnake.game.journey.Scene.happened.<anonymous>' call
              var it_0 = charSequenceGet(this_4, index_0);
              if (!isDigit(it_0)) {
                tmp$ret$9 = charSequenceSubSequence(this_4, 0, index_0 + 1 | 0);
                break $l$block_3;
              }
            }
             while (0 <= inductionVariable_1);
          tmp$ret$9 = '';
        }

        var tmp$ret$10 = toString_1(tmp$ret$9);
        spray$default(this, e.x_1, e.y_1, 10, null, tmp_4.colorOf_guk6u8_k$(tmp$ret$10), 4.0, 0.4);
        break;
      case 'plateOn':
        var tmp_5 = Companion_getInstance_21();
        // Inline function 'kotlin.text.trimEnd' call

        var this_5 = e.tag_1;
        var tmp$ret$12;
        $l$block_4: {
          // Inline function 'kotlin.text.trimEnd' call
          var this_6 = isCharSequence(this_5) ? this_5 : THROW_CCE();
          var inductionVariable_2 = charSequenceLength(this_6) - 1 | 0;
          if (0 <= inductionVariable_2)
            do {
              var index_1 = inductionVariable_2;
              inductionVariable_2 = inductionVariable_2 + -1 | 0;
              // Inline function 'com.davidsnake.game.journey.Scene.happened.<anonymous>' call
              var it_1 = charSequenceGet(this_6, index_1);
              if (!isDigit(it_1)) {
                tmp$ret$12 = charSequenceSubSequence(this_6, 0, index_1 + 1 | 0);
                break $l$block_4;
              }
            }
             while (0 <= inductionVariable_2);
          tmp$ret$12 = '';
        }

        var tmp$ret$13 = toString_1(tmp$ret$12);
        spray$default(this, e.x_1, e.y_1, 5, null, tmp_5.colorOf_guk6u8_k$(tmp$ret$13), 3.0, 0.3);
        break;
      case 'lamp':
        spray$default(this, e.x_1, e.y_1, 12, 'spark', 0, 3.0, 0.6);
        break;
      case 'stop':
        spray$default(this, e.x_1 + 0.4 * dx(this.g_1.dir_1), e.y_1 + 0.4 * dy(this.g_1.dir_1), 3, null, 1728053247, 1.6, 0.25, 6.0);
        break;
      case 'stick':
        spray$default(this, e.x_1, e.y_1, 5, null, -4161472, 3.0, 0.3, 4.0);
        break;
      case 'splash':
        if (e.tag_1 === 'boat') {
          spray$default(this, e.x_1, e.y_1, 14, null, -855638017, 4.0, 0.5, 6.0);
        }

        break;
      case 'swept':
        spray$default(this, e.x_1, e.y_1, 30, null, -855638017, 5.0, 0.7, 7.0);
        break;
      case 'gong':
        spray$default(this, e.x_1, e.y_1, 16, 'spark', 0, 5.0, 0.6);
        break;
      case 'cutRope':
        spray$default(this, e.x_1, e.y_1, 10, null, -3561877, 4.0, 0.5, 4.0);
        var tmp5_iterator = this.decor_1.iterator_jk1svi_k$();
        while (tmp5_iterator.hasNext_bitz1p_k$()) {
          var d = tmp5_iterator.next_20eer_k$();
          var tmp_6;
          if (!(d.fall_1 == null)) {
            var tmp6_safe_receiver = d.off_1;
            tmp_6 = (tmp6_safe_receiver == null ? null : tmp6_safe_receiver.name_1) === e.tag_1;
          } else {
            tmp_6 = false;
          }
          if (tmp_6) {
            // Inline function 'kotlin.let' call
            // Inline function 'kotlin.contracts.contract' call
            // Inline function 'com.davidsnake.game.journey.Scene.happened.<anonymous>' call
            var name_for_destructuring_parameter_0_fjsvno = d.fall_1;
            // Inline function 'kotlin.collections.component1' call
            var x0 = name_for_destructuring_parameter_0_fjsvno.get_c1px32_k$(0);
            // Inline function 'kotlin.collections.component2' call
            var y0 = name_for_destructuring_parameter_0_fjsvno.get_c1px32_k$(1);
            // Inline function 'kotlin.collections.component3' call
            var x1 = name_for_destructuring_parameter_0_fjsvno.get_c1px32_k$(2);
            // Inline function 'kotlin.collections.component4' call
            var y1 = name_for_destructuring_parameter_0_fjsvno.get_c1px32_k$(3);
            // Inline function 'kotlin.collections.component5' call
            var deg = name_for_destructuring_parameter_0_fjsvno.get_c1px32_k$(4);
            var a_0 = (deg - 90) * get_PI() / 180;
            // Inline function 'kotlin.math.hypot' call
            var x_0 = d.x_1 - x0;
            var y_0 = d.y_1 - y0;
            var far = 2 * hypot(x_0, y_0);
            // Inline function 'kotlin.doubleArrayOf' call
            var tmp_7 = this.clock_1;
            var tmp_8 = tmp_7 + imul(110, 5) / 1000.0;
            // Inline function 'kotlin.math.cos' call
            var tmp_9 = x1 + Math.cos(a_0) * far;
            // Inline function 'kotlin.math.sin' call
            var tmp$ret$21 = Math.sin(a_0);
            var tmp$ret$22 = new Float64Array([tmp_8, x1, y1, tmp_9, y1 + tmp$ret$21 * far]);
            this.thuds_1.add_utx5q5_k$(tmp$ret$22);
          }
        }

        break;
      case 'star':
        spray$default(this, e.x_1, e.y_1, 14, 'spark', 0, 4.0, 0.7);
        break;
      case 'portal':
        spray$default(this, e.x_1, e.y_1, 14, null, Companion_getInstance_21().colorOf_guk6u8_k$(e.tag_1), 4.0, 0.5);
        wave$default(this, e.x_1, e.y_1, Companion_getInstance_21().colorOf_guk6u8_k$(e.tag_1), 0.35, 1.6, 0.2, 7.0);
        break;
      case 'portalOut':
        var c = Companion_getInstance_21().colorOf_guk6u8_k$(e.tag_1);
        spray$default(this, e.x_1, e.y_1, 34, null, c, 9.0, 0.8, 7.0);
        spray$default(this, e.x_1, e.y_1, 16, 'spark', 0, 7.0, 0.8, 1.5);
        var inductionVariable_3 = 0;
        if (inductionVariable_3 <= 2)
          do {
            var i_0 = inductionVariable_3;
            inductionVariable_3 = inductionVariable_3 + 1 | 0;
            wave(this, e.x_1, e.y_1, i_0 === 1 ? 16777215 : c, 0.55 + 0.12 * i_0, 0.3, 2.4 + 1.1 * i_0, 13.0 - imul(3, i_0), 0.09 * i_0);
          }
           while (inductionVariable_3 <= 2);
        // Inline function 'kotlin.repeat' call

        // Inline function 'kotlin.contracts.contract' call

        var inductionVariable_4 = 0;
        if (inductionVariable_4 < 14)
          do {
            var index_2 = inductionVariable_4;
            inductionVariable_4 = inductionVariable_4 + 1 | 0;
            // Inline function 'com.davidsnake.game.journey.Scene.happened.<anonymous>' call
            var v = 5 + 11 * this.rng_1.nextDouble_s2xvfg_k$();
            var w = (this.rng_1.nextDouble_s2xvfg_k$() - 0.5) * 2.4;
            this.bits_1.add_utx5q5_k$(new Bit(e.x_1, e.y_1, dx(e.n_1) * v + dy(e.n_1) * w, dy(e.n_1) * v + dx(e.n_1) * w, this.clock_1, 0.4 + 0.3 * this.rng_1.nextDouble_s2xvfg_k$(), null, -1, 5.0, 0.0));
          }
           while (inductionVariable_4 < 14);
        break;
      case 'stoneOut':
        spray$default(this, e.x_1, e.y_1, 8, null, Companion_getInstance_21().colorOf_guk6u8_k$(e.tag_1), 5.0, 0.4);
        wave$default(this, e.x_1, e.y_1, Companion_getInstance_21().colorOf_guk6u8_k$(e.tag_1), 0.35, 0.3, 1.6, 6.0);
        break;
      case 'sling':
        spray$default(this, e.x_1, e.y_1, 9, null, -1517392, 3.5, 0.35, 5.0);
        wave$default(this, e.x_1, e.y_1, 16777215, 0.3, 0.3, 1.3, 6.0);
        break;
      case 'clack':
        spray$default(this, e.x_1, e.y_1, 9, null, -3618608, 4.5, 0.4, 5.0);
        this.g_1.camera_1.shake_1 = 0.12;
        break;
      case 'wool':
        spray$default(this, e.x_1, e.y_1, 10, null, -592660, 2.6, 0.8, 7.0);
        if (e.tag_1 === 'spear') {
          var tmp$ret$26;
          $l$block_5: {
            // Inline function 'kotlin.collections.firstOrNull' call
            var tmp0_iterator_1 = this.g_1.sheep_1.iterator_jk1svi_k$();
            while (tmp0_iterator_1.hasNext_bitz1p_k$()) {
              var element_1 = tmp0_iterator_1.next_20eer_k$();
              // Inline function 'com.davidsnake.game.journey.Scene.happened.<anonymous>' call
              if (element_1.x_1 === numberToInt(e.x_1) ? element_1.y_1 === numberToInt(e.y_1) : false) {
                tmp$ret$26 = element_1;
                break $l$block_5;
              }
            }
            tmp$ret$26 = null;
          }
          var tmp8_safe_receiver = tmp$ret$26;
          if (tmp8_safe_receiver == null)
            null;
          else {
            // Inline function 'kotlin.let' call
            // Inline function 'kotlin.contracts.contract' call
            // Inline function 'kotlin.let' call
            // Inline function 'kotlin.collections.getOrPut' call
            var this_7 = this.pins_1;
            var value = this_7.get_wei43m_k$(tmp8_safe_receiver);
            var tmp_10;
            if (value == null) {
              // Inline function 'com.davidsnake.game.journey.Scene.happened.<anonymous>.<anonymous>' call
              var answer = ArrayList_init_$Create$();
              this_7.put_4fpzoq_k$(tmp8_safe_receiver, answer);
              tmp_10 = answer;
            } else {
              tmp_10 = value;
            }
            // Inline function 'kotlin.contracts.contract' call
            var l = tmp_10;
            l.add_utx5q5_k$(new Pair(this.clock_1, e.n_1));
            var tmp_11;
            if (l.get_size_woubt6_k$() > 6) {
              l.removeAt_6niowx_k$(0);
              tmp_11 = Unit_instance;
            }
          }
        }

        break;
      case 'clang':
        spray$default(this, e.x_1, e.y_1, 12, 'spark', 0, 6.0, 0.5, 1.2);
        wave$default(this, e.x_1, e.y_1, 16777215, 0.3, 0.2, 1.4, 6.0);
        this.g_1.camera_1.shake_1 = 0.15;
        break;
      case 'reels':
        spray$default(this, e.x_1, e.y_1 - 1, 22, 'spark', 0, 7.0, 0.8, 1.6);
        wave$default(this, e.x_1, e.y_1 - 1, 16771216, 0.5, 0.3, 2.6, 10.0);
        this.g_1.camera_1.shake_1 = 0.6;
        break;
      case 'felled':
        spray(this, e.x_1, e.y_1, 40, null, -1519456, 8.0, 1.2, 7.0, 6.0);
        spray$default(this, e.x_1, e.y_1, 24, 'spark', 0, 7.0, 1.2, 1.5);
        this.g_1.camera_1.shake_1 = 0.5;
        var tmp9_iterator = this.g_1.towers_1.iterator_jk1svi_k$();
        while (tmp9_iterator.hasNext_bitz1p_k$()) {
          var a_1 = tmp9_iterator.next_20eer_k$();
          var tmp10_safe_receiver = a_1.ch_1;
          if ((tmp10_safe_receiver == null ? null : tmp10_safe_receiver.name_1) === e.tag_1) {
            var tmp$ret$32;
            $l$block_6: {
              // Inline function 'kotlin.collections.firstOrNull' call
              var tmp0_iterator_2 = this.decor_1.iterator_jk1svi_k$();
              while (tmp0_iterator_2.hasNext_bitz1p_k$()) {
                var element_2 = tmp0_iterator_2.next_20eer_k$();
                // Inline function 'com.davidsnake.game.journey.Scene.happened.<anonymous>' call
                if (element_2.sprite_1 === a_1.skin_1 + '_down') {
                  tmp$ret$32 = element_2;
                  break $l$block_6;
                }
              }
              tmp$ret$32 = null;
            }
            var tmp11_safe_receiver = tmp$ret$32;
            if (tmp11_safe_receiver == null)
              null;
            else {
              // Inline function 'kotlin.let' call
              // Inline function 'kotlin.contracts.contract' call
              // Inline function 'com.davidsnake.game.journey.Scene.happened.<anonymous>' call
              // Inline function 'kotlin.doubleArrayOf' call
              var tmp_12 = this.clock_1;
              var tmp$ret$33 = new Float64Array([tmp_12 + imul(110, 5) / 1000.0, tmp11_safe_receiver.x_1 + 4, tmp11_safe_receiver.y_1, tmp11_safe_receiver.x_1 - 4, tmp11_safe_receiver.y_1]);
              this.thuds_1.add_utx5q5_k$(tmp$ret$33);
            }
          }
        }

        break;
      case 'dazed':
        spray$default(this, e.x_1, e.y_1, 14, 'spark', 0, 5.0, 0.9, 1.3);
        break;
      case 'sun':
        spray$default(this, e.x_1, e.y_1, 26, 'spark', 0, 8.0, 1.0, 1.5);
        var inductionVariable_5 = 0;
        if (inductionVariable_5 <= 2)
          do {
            var i_1 = inductionVariable_5;
            inductionVariable_5 = inductionVariable_5 + 1 | 0;
            wave(this, e.x_1, e.y_1, 16764992, 0.8, 0.4, 5.0 + imul(5, i_1), 12.0, 0.12 * i_1);
          }
           while (inductionVariable_5 <= 2);
        break;
      case 'lap':
        this.g_1.camera_1.shake_1 = 0.35 + 0.05 * e.n_1;
        var tmp13_iterator = this.g_1.laps_1.iterator_jk1svi_k$();
        while (tmp13_iterator.hasNext_bitz1p_k$()) {
          var l_0 = tmp13_iterator.next_20eer_k$();
          if (l_0.ch_1.name_1 === e.tag_1) {
            // Inline function 'kotlin.repeat' call
            // Inline function 'kotlin.contracts.contract' call
            var inductionVariable_6 = 0;
            if (inductionVariable_6 < 10)
              do {
                var index_3 = inductionVariable_6;
                inductionVariable_6 = inductionVariable_6 + 1 | 0;
                // Inline function 'com.davidsnake.game.journey.Scene.happened.<anonymous>' call
                spray$default(this, l_0.x0__1 - 0.5 + this.rng_1.nextDouble_s2xvfg_k$() * ((l_0.x1__1 - l_0.x0__1 | 0) + 1 | 0), l_0.y0__1 - 0.5 + this.rng_1.nextDouble_s2xvfg_k$() * ((l_0.y1__1 - l_0.y0__1 | 0) + 1 | 0), 2, null, -2707338, 3.0, 0.6, 6.0);
              }
               while (inductionVariable_6 < 10);
          }
        }

        break;
      case 'crown':
        spray$default(this, e.x_1, e.y_1, 60, 'spark', 0, 8.0, 1.6);
        break;
      case 'gateOpen':
        spray$default(this, e.x_1, e.y_1, 8, null, -1996488705, 3.0, 0.4);
        break;
      case 'harpBack':
        spray$default(this, e.x_1, e.y_1, 5, 'spark', 0, 2.0, 0.5);
        break;
      case 'look':
        this.looks_1 = this.looks_1 + 1 | 0;
        this.caption_1 = this.captions_1.get_wei43m_k$(e.tag_1);
        this.titlePlace_1 = null;
        this.captionAt_1 = this.clock_1;
        this.captionEnd_1 = this.clock_1 + 4.0;
        break;
    }
  };
  protoOf(Scene).step_kg6zje_k$ = function (dt) {
    this.clock_1 = this.clock_1 + dt;
    removeAll(this.waves_1, Scene$step$lambda(this));
    removeAll(this.thuds_1, Scene$step$lambda_0(this));
    removeAll(this.flights_1, Scene$step$lambda_1(this));
    var i = 0;
    $l$loop: while (i < this.bits_1.get_size_woubt6_k$()) {
      var b = this.bits_1.get_c1px32_k$(i);
      var age = this.clock_1 - b.born_1;
      if (age > b.life_1) {
        this.bits_1.removeAt_6niowx_k$(i);
        continue $l$loop;
      }
      if (b.homing_1) {
        // Inline function 'kotlin.math.min' call
        // Inline function 'kotlin.math.max' call
        var b_0 = b.life_1 - age + dt;
        var b_1 = dt / Math.max(0.001, b_0);
        var k = Math.min(1.0, b_1);
        b.x_1 = b.x_1 + (b.tx_1 - b.x_1) * k;
        b.y_1 = b.y_1 + (b.ty_1 - b.y_1) * k;
      } else {
        b.x_1 = b.x_1 + b.vx_1 * dt;
        b.y_1 = b.y_1 + b.vy_1 * dt;
        b.vx_1 = b.vx_1 * (1 - 3 * dt);
        b.vy_1 = b.vy_1 * (1 - 3 * dt) + b.grav_1 * dt;
      }
      i = i + 1 | 0;
    }
    var tmp7_iterator = this.wires_1.iterator_jk1svi_k$();
    $l$loop_1: while (tmp7_iterator.hasNext_bitz1p_k$()) {
      var w = tmp7_iterator.next_20eer_k$();
      var d = burnt(this, w);
      if (d < 0.0 ? true : this.rng_1.nextDouble_s2xvfg_k$() > dt * 40)
        continue $l$loop_1;
      var tmp8_elvis_lhs = along_0(this, w, d);
      var tmp;
      if (tmp8_elvis_lhs == null) {
        continue $l$loop_1;
      } else {
        tmp = tmp8_elvis_lhs;
      }
      var tmp9_container = tmp;
      var x = tmp9_container.component1_7eebsc_k$();
      var y = tmp9_container.component2_7eebsb_k$();
      if (seen$default(this, x, y)) {
        spray(this, x, y, 1, null, this.rng_1.nextBoolean_nfdk1h_k$() ? -12224 : -30176, 3.5, 0.35, 5.0, 5.0);
      }
    }
    var tmp10_iterator = this.brought_1.iterator_jk1svi_k$();
    while (tmp10_iterator.hasNext_bitz1p_k$()) {
      var ch = tmp10_iterator.next_20eer_k$();
      if (!shows(this, ch)) {
        this.began_1.remove_gppy8k_k$(ch);
      } else {
        // Inline function 'kotlin.collections.contains' call
        // Inline function 'kotlin.collections.containsKey' call
        var this_0 = this.began_1;
        if (!(isInterface(this_0, Map_0) ? this_0 : THROW_CCE()).containsKey_aw81wo_k$(ch)) {
          // Inline function 'kotlin.collections.set' call
          var this_1 = this.began_1;
          var tmp_0;
          var tmp$ret$4;
          $l$block_0: {
            // Inline function 'kotlin.collections.any' call
            var this_2 = ch.sources_1;
            var tmp_1;
            if (isInterface(this_2, Collection)) {
              tmp_1 = this_2.isEmpty_y1axqb_k$();
            } else {
              tmp_1 = false;
            }
            if (tmp_1) {
              tmp$ret$4 = false;
              break $l$block_0;
            }
            var tmp0_iterator = this_2.iterator_jk1svi_k$();
            while (tmp0_iterator.hasNext_bitz1p_k$()) {
              var element = tmp0_iterator.next_20eer_k$();
              // Inline function 'com.davidsnake.game.journey.Scene.step.<anonymous>' call
              var tmp_2 = element.get_onAt_woru7v_k$();
              if (tmp_2 === -9999) {
                tmp$ret$4 = true;
                break $l$block_0;
              }
            }
            tmp$ret$4 = false;
          }
          if (tmp$ret$4) {
            tmp_0 = this.clock_1 - 1000;
          } else {
            tmp_0 = this.clock_1;
          }
          var value = tmp_0;
          this_1.put_4fpzoq_k$(ch, value);
        }
      }
    }
    var tmp$ret$6;
    $l$block_2: {
      // Inline function 'kotlin.collections.any' call
      var this_3 = this.g_1.darks_1;
      var tmp_3;
      if (isInterface(this_3, Collection)) {
        tmp_3 = this_3.isEmpty_y1axqb_k$();
      } else {
        tmp_3 = false;
      }
      if (tmp_3) {
        tmp$ret$6 = false;
        break $l$block_2;
      }
      var tmp0_iterator_0 = this_3.iterator_jk1svi_k$();
      while (tmp0_iterator_0.hasNext_bitz1p_k$()) {
        var element_0 = tmp0_iterator_0.next_20eer_k$();
        // Inline function 'com.davidsnake.game.journey.Scene.step.<anonymous>' call
        if (element_0.has_mybgva_k$(this.g_1.headX_1, this.g_1.headY_1)) {
          tmp$ret$6 = true;
          break $l$block_2;
        }
      }
      tmp$ret$6 = false;
    }
    var dark = tmp$ret$6;
    var tmp_4 = this;
    var tmp_5 = this.nightNow_1;
    var tmp_6 = (dark ? this.g_1.looking_1 ? 0.66 : 1.0 : 0.0) - this.nightNow_1;
    // Inline function 'kotlin.math.min' call
    var b_2 = dt * 2.2;
    tmp_4.nightNow_1 = tmp_5 + tmp_6 * Math.min(1.0, b_2);
    var tmp_7;
    if (step$beneath(this, this.g_1.headX_1, this.g_1.headY_1)) {
      tmp_7 = true;
    } else {
      var tmp$ret$9;
      $l$block_4: {
        // Inline function 'kotlin.collections.any' call
        var this_4 = this.g_1.towers_1;
        var tmp_8;
        if (isInterface(this_4, Collection)) {
          tmp_8 = this_4.isEmpty_y1axqb_k$();
        } else {
          tmp_8 = false;
        }
        if (tmp_8) {
          tmp$ret$9 = false;
          break $l$block_4;
        }
        var tmp0_iterator_1 = this_4.iterator_jk1svi_k$();
        while (tmp0_iterator_1.hasNext_bitz1p_k$()) {
          var element_1 = tmp0_iterator_1.next_20eer_k$();
          // Inline function 'com.davidsnake.game.journey.Scene.step.<anonymous>' call
          if (((element_1.skin_1 === '' ? element_1.get_px_kntnqn_k$() > this.g_1.camera_1.left_7c74x_k$(1.0) - 1 : false) ? element_1.get_py_kntnqm_k$() > this.g_1.camera_1.top_ar4hin_k$(1.0) - 1 : false) ? step$beneath(this, element_1.get_px_kntnqn_k$(), element_1.get_py_kntnqm_k$()) : false) {
            tmp$ret$9 = true;
            break $l$block_4;
          }
        }
        tmp$ret$9 = false;
      }
      tmp_7 = tmp$ret$9;
    }
    var under = tmp_7;
    var tmp_9 = this;
    var tmp_10 = this.countNow_1;
    var tmp_11 = (under ? 0.25 : 1.0) - this.countNow_1;
    // Inline function 'kotlin.math.min' call
    var b_3 = dt * 9;
    tmp_9.countNow_1 = tmp_10 + tmp_11 * Math.min(1.0, b_3);
    var z = this.g_1.map_1.zoneAt_6l0jg9_k$(this.g_1.get_ox_kntnri_k$());
    if (!(z === this.titleZone_1) ? this.g_1.revealAt_1 >= 0 ? true : this.g_1.revealAt_1 < -1 : false) {
      this.titleAt_1 = ((this.titleZone_1 == null ? this.g_1.revealAt_1 < -1 : false) ? (this.g_1.get_ox_kntnri_k$() - z.x0__1 | 0) > 15 : false) ? -99.0 : this.clock_1 + 0.6;
      this.titleZone_1 = z;
    }
  };
  protoOf(Scene).draw_hmyuoq_k$ = function (c, width, height, part) {
    var s = height / (this.g_1.viewH_1 * 48);
    this.l_1 = this.g_1.camera_1.left_7c74x_k$(part);
    this.t_1 = this.g_1.camera_1.top_ar4hin_k$(part);
    var f = this.g_1.get_held_won7ni_k$() ? 1.0 : part;
    var sh = this.g_1.camera_1.shake_1;
    var tmp;
    if (sh > 0.0) {
      // Inline function 'kotlin.math.max' call
      var a = -0.5 - this.l_1;
      // Inline function 'kotlin.math.min' call
      var a_0 = this.g_1.map_1.w_1 - 0.5 - this.g_1.viewW_1 - this.l_1;
      // Inline function 'kotlin.math.sin' call
      var x = this.clock_1 * 71;
      var b = Math.sin(x) * sh * 0.25;
      var b_0 = Math.min(a_0, b);
      tmp = Math.max(a, b_0);
    } else {
      tmp = 0.0;
    }
    var jx = tmp;
    var tmp_0;
    if (sh > 0.0) {
      // Inline function 'kotlin.math.max' call
      var a_1 = -0.5 - this.t_1;
      // Inline function 'kotlin.math.min' call
      var a_2 = this.g_1.map_1.h_1 - 0.5 - this.g_1.viewH_1 - this.t_1;
      // Inline function 'kotlin.math.cos' call
      var x_0 = this.clock_1 * 83;
      var b_1 = Math.cos(x_0) * sh * 0.25;
      var b_2 = Math.min(a_2, b_1);
      tmp_0 = Math.max(a_1, b_2);
    } else {
      tmp_0 = 0.0;
    }
    var jy = tmp_0;
    c.save_fbe7h_k$();
    c.scale_ba85bu_k$(s, s);
    c.move_erq98h_k$(-(this.l_1 + 0.5 + jx) * 48, -(this.t_1 + 0.5 + jy) * 48);
    // Inline function 'kotlin.math.max' call
    // Inline function 'kotlin.math.floor' call
    var x_1 = (this.l_1 + 0.5) / 20;
    var tmp$ret$6 = Math.floor(x_1);
    var b_3 = numberToInt(tmp$ret$6);
    var i0 = Math.max(0, b_3);
    // Inline function 'kotlin.math.min' call
    var a_3 = (this.g_1.map_1.w_1 - 1 | 0) / 20 | 0;
    // Inline function 'kotlin.math.floor' call
    var x_2 = (this.l_1 + 0.5 + this.g_1.viewW_1) / 20;
    var tmp$ret$8 = Math.floor(x_2);
    var b_4 = numberToInt(tmp$ret$8);
    var i1 = Math.min(a_3, b_4);
    var inductionVariable = i0;
    if (inductionVariable <= i1)
      do {
        var i = inductionVariable;
        inductionVariable = inductionVariable + 1 | 0;
        if (!c.slice_odpjv2_k$(i, imul(imul(i, 20), 48))) {
          c.box_6fpasd_k$(imul(imul(i, 20), 48), 0.0, 960.0, imul(this.g_1.map_1.h_1, 48), -9543088);
        }
      }
       while (!(i === i1));
    var tmp1_iterator = this.g_1.seas_1.iterator_jk1svi_k$();
    while (tmp1_iterator.hasNext_bitz1p_k$()) {
      var s1 = tmp1_iterator.next_20eer_k$();
      drawSea(this, c, s1);
    }
    var tmp2_iterator = this.decor_1.iterator_jk1svi_k$();
    while (tmp2_iterator.hasNext_bitz1p_k$()) {
      var d = tmp2_iterator.next_20eer_k$();
      if (!d.top_1) {
        drawDecor(this, c, d);
      }
    }
    var inductionVariable_0 = 0;
    if (inductionVariable_0 <= 1)
      do {
        var lit = inductionVariable_0;
        inductionVariable_0 = inductionVariable_0 + 1 | 0;
        var tmp4_iterator = this.wires_1.iterator_jk1svi_k$();
        while (tmp4_iterator.hasNext_bitz1p_k$()) {
          var w = tmp4_iterator.next_20eer_k$();
          var tmp5_safe_receiver = sourceOf(this, w);
          var tmp6_elvis_lhs = tmp5_safe_receiver == null ? null : tmp5_safe_receiver.get_on_kntnrs_k$();
          if ((tmp6_elvis_lhs == null ? w.ch_1.get_on_kntnrs_k$() : tmp6_elvis_lhs) === (lit === 1)) {
            drawWire(this, c, w);
          }
        }
      }
       while (inductionVariable_0 <= 1);
    var tmp7_iterator = this.g_1.bridges_1.iterator_jk1svi_k$();
    while (tmp7_iterator.hasNext_bitz1p_k$()) {
      var b_5 = tmp7_iterator.next_20eer_k$();
      drawBridge(this, c, b_5);
    }
    var tmp8_iterator = this.g_1.buttons_1.iterator_jk1svi_k$();
    while (tmp8_iterator.hasNext_bitz1p_k$()) {
      var b_6 = tmp8_iterator.next_20eer_k$();
      if (seen(this, b_6.get_midX_woqhcp_k$(), b_6.get_midY_woqhcq_k$(), 3.0)) {
        if (b_6.x1__1 > b_6.x_1 ? true : b_6.y1__1 > b_6.y_1) {
          var inductionVariable_1 = 0;
          if (inductionVariable_1 <= 1)
            do {
              var pass = inductionVariable_1;
              inductionVariable_1 = inductionVariable_1 + 1 | 0;
              c.line_9t8458_k$(px(this, b_6.x_1), px(this, b_6.y_1), px(this, b_6.x1__1), px(this, b_6.y1__1), pass === 0 ? 44.0 : 38.0, pass === 0 ? -15724528 : -4933436);
            }
             while (inductionVariable_1 <= 1);
        }
        // Inline function 'com.davidsnake.game.journey.Scene.each' call
        var inductionVariable_2 = b_6.get_y_1mhr68_k$();
        var last = b_6.get_y1_kntnkv_k$();
        if (inductionVariable_2 <= last)
          do {
            var y = inductionVariable_2;
            inductionVariable_2 = inductionVariable_2 + 1 | 0;
            var inductionVariable_3 = b_6.get_x_1mhr67_k$();
            var last_0 = b_6.get_x1_kntnlq_k$();
            if (inductionVariable_3 <= last_0)
              do {
                var x_3 = inductionVariable_3;
                inductionVariable_3 = inductionVariable_3 + 1 | 0;
                // Inline function 'com.davidsnake.game.journey.Scene.draw.<anonymous>' call
                var x_4 = x_3;
                var y_0 = y;
                var sea = this.seaOf_1.get_wei43m_k$(b_6);
                if ((b_6.hold_1 > 0 ? !b_6.done_1 : false) ? true : !(sea == null)) {
                  dial(this, c, px(this, x_4), px(this, y_0), 27.0);
                }
                c.sprite_gv0sud_k$('button_' + b_6.ch_1.color_1 + '_' + (b_6.on_1 ? 1 : 0), px(this, x_4), px(this, y_0));
                if (b_6.get_runs_wotxg1_k$()) {
                  bow(this, c, px(this, x_4), px(this, y_0), 27.0, 5.0, this.g_1.left_wgzu6u_k$(b_6), Companion_getInstance_21().colorOf_guk6u8_k$(b_6.ch_1.color_1));
                } else if (!(sea == null) ? sea.t_1 >= 0 : false) {
                  bow(this, c, px(this, x_4), px(this, y_0), 27.0, 5.0, sea.left_1z407_k$(), Companion_getInstance_21().colorOf_guk6u8_k$(b_6.ch_1.color_1));
                }
              }
               while (!(x_3 === last_0));
          }
           while (!(y === last));
      }
    }
    var tmp10_iterator = this.g_1.plates_1.iterator_jk1svi_k$();
    while (tmp10_iterator.hasNext_bitz1p_k$()) {
      var b_7 = tmp10_iterator.next_20eer_k$();
      if (seen(this, b_7.get_midX_woqhcp_k$(), b_7.get_midY_woqhcq_k$(), 3.0)) {
        drawPlate(this, c, b_7);
      }
    }
    var tmp11_iterator = this.g_1.slings_1.iterator_jk1svi_k$();
    while (tmp11_iterator.hasNext_bitz1p_k$()) {
      var a_4 = tmp11_iterator.next_20eer_k$();
      if (seen$default(this, a_4.x_1, a_4.y_1)) {
        c.sprite_gv0sud_k$('sling_' + (a_4.empty_1 === 0 ? 1 : 0), px(this, a_4.x_1), px(this, a_4.y_1));
        if (a_4.empty_1 > 0) {
          var tmp_1 = px(this, a_4.x_1);
          var tmp_2 = px(this, a_4.y_1);
          var tmp_3 = a_4.empty_1;
          c.arc_5txd9y_k$(tmp_1, tmp_2, 23.0, 4.0, 0.0, 360.0 * (1 - tmp_3 / 600), -5608394);
        }
      }
    }
    var tmp12_iterator = this.g_1.suns_1.iterator_jk1svi_k$();
    while (tmp12_iterator.hasNext_bitz1p_k$()) {
      var a_5 = tmp12_iterator.next_20eer_k$();
      drawSun(this, c, a_5);
    }
    var tmp13_iterator = this.g_1.lamps_1.iterator_jk1svi_k$();
    while (tmp13_iterator.hasNext_bitz1p_k$()) {
      var a_6 = tmp13_iterator.next_20eer_k$();
      drawLamp(this, c, a_6);
    }
    var tmp14_iterator = this.g_1.portals_1.iterator_jk1svi_k$();
    while (tmp14_iterator.hasNext_bitz1p_k$()) {
      var a_7 = tmp14_iterator.next_20eer_k$();
      drawPortal(this, c, a_7);
    }
    drawStars(this, c);
    var tmp15_iterator = this.g_1.stuckSpears_1.iterator_jk1svi_k$();
    while (tmp15_iterator.hasNext_bitz1p_k$()) {
      var a_8 = tmp15_iterator.next_20eer_k$();
      if (seen$default(this, a_8.x_1, a_8.y_1)) {
        var tmp_4 = this.g_1.now_1 - a_8.at_1 | 0;
        var age = imul(tmp_4, 5) / 1000.0;
        // Inline function 'kotlin.math.max' call
        // Inline function 'kotlin.math.min' call
        var b_8 = 9.0 - age;
        var b_9 = Math.min(1.0, b_8);
        var tmp$ret$11 = Math.max(0.0, b_9);
        c.alpha_laayra_k$(tmp$ret$11);
        turned$default(this, c, 'spear_stuck', a_8.x_1, a_8.y_1, a_8.d_1 * 90.0);
        c.alpha_laayra_k$(1.0);
      }
    }
    if (this.g_1.crownX_1 >= 0 ? !this.g_1.state_1.equals(State_WON_getInstance()) : false) {
      drawCrown(this, c);
    }
    var tmp16_iterator = this.g_1.harps_1.iterator_jk1svi_k$();
    while (tmp16_iterator.hasNext_bitz1p_k$()) {
      var h = tmp16_iterator.next_20eer_k$();
      if (!h.taken_1) {
        drawHarp$default(this, c, h);
      }
    }
    var tmp17_iterator = this.g_1.targets_1.iterator_jk1svi_k$();
    while (tmp17_iterator.hasNext_bitz1p_k$()) {
      var a_9 = tmp17_iterator.next_20eer_k$();
      drawTarget(this, c, a_9);
    }
    var tmp18_iterator = this.g_1.sheep_1.iterator_jk1svi_k$();
    while (tmp18_iterator.hasNext_bitz1p_k$()) {
      var a_10 = tmp18_iterator.next_20eer_k$();
      drawSheep(this, c, a_10);
    }
    var tmp19_iterator = this.g_1.twins_1.iterator_jk1svi_k$();
    while (tmp19_iterator.hasNext_bitz1p_k$()) {
      var a_11 = tmp19_iterator.next_20eer_k$();
      drawTwin(this, c, a_11, f);
    }
    var tmp20_iterator = this.shades_1.iterator_jk1svi_k$();
    while (tmp20_iterator.hasNext_bitz1p_k$()) {
      var a_12 = tmp20_iterator.next_20eer_k$();
      if (this.nightNow_1 < 0.99 ? seen(this, a_12.x_1, a_12.y_1, a_12.r_1) : false) {
        var tmp$ret$12;
        $l$block_0: {
          // Inline function 'kotlin.collections.minByOrNull' call
          var iterator = a_12.mouths_1.iterator_jk1svi_k$();
          if (!iterator.hasNext_bitz1p_k$()) {
            tmp$ret$12 = null;
            break $l$block_0;
          }
          var minElem = iterator.next_20eer_k$();
          if (!iterator.hasNext_bitz1p_k$()) {
            tmp$ret$12 = minElem;
            break $l$block_0;
          }
          // Inline function 'com.davidsnake.game.journey.Scene.draw.<anonymous>' call
          var it = minElem;
          var minValue = this.g_1.distance_jqckuj_k$(it.first_1, it.second_1);
          do {
            var e = iterator.next_20eer_k$();
            // Inline function 'com.davidsnake.game.journey.Scene.draw.<anonymous>' call
            var v = this.g_1.distance_jqckuj_k$(e.first_1, e.second_1);
            if (compareTo(minValue, v) > 0) {
              minElem = e;
              minValue = v;
            }
          }
           while (iterator.hasNext_bitz1p_k$());
          tmp$ret$12 = minElem;
        }
        var tmp21_elvis_lhs = tmp$ret$12;
        var m = tmp21_elvis_lhs == null ? new Pair(-99.0, -99.0) : tmp21_elvis_lhs;
        c.night_6dhu15_k$(px(this, m.first_1), px(this, m.second_1), 216.0, 0.93 * (1 - this.nightNow_1), a_12.cells_1);
        var tmp22_iterator = this.g_1.harps_1.iterator_jk1svi_k$();
        while (tmp22_iterator.hasNext_bitz1p_k$()) {
          var h_0 = tmp22_iterator.next_20eer_k$();
          if (!h_0.taken_1 ? a_12.d_1.has_mybgva_k$(h_0.x_1, h_0.y_1) : false) {
            drawHarp(this, c, h_0, 0.75 * (1 - this.nightNow_1));
          }
        }
      }
    }
    drawCover(this, c);
    var tmp23_iterator = this.g_1.gates_1.iterator_jk1svi_k$();
    while (tmp23_iterator.hasNext_bitz1p_k$()) {
      var a_13 = tmp23_iterator.next_20eer_k$();
      drawGate(this, c, a_13);
    }
    var tmp24_iterator = this.g_1.gates_1.iterator_jk1svi_k$();
    while (tmp24_iterator.hasNext_bitz1p_k$()) {
      var a_14 = tmp24_iterator.next_20eer_k$();
      if (!a_14.bare_1 ? !a_14.wall_1 : false) {
        drawPegs(this, c, pegs(this, a_14), a_14.keptAt_1);
      }
    }
    var tmp25_iterator = this.g_1.bridges_1.iterator_jk1svi_k$();
    while (tmp25_iterator.hasNext_bitz1p_k$()) {
      var b_10 = tmp25_iterator.next_20eer_k$();
      if (!b_10.bare_1) {
        drawPegs(this, c, pegs_0(this, b_10), b_10.keptAt_1);
      }
    }
    var tmp26_iterator = this.g_1.sauls_1.iterator_jk1svi_k$();
    while (tmp26_iterator.hasNext_bitz1p_k$()) {
      var a_15 = tmp26_iterator.next_20eer_k$();
      drawAim(this, c, a_15);
    }
    var tmp27_iterator = this.g_1.gates_1.iterator_jk1svi_k$();
    while (tmp27_iterator.hasNext_bitz1p_k$()) {
      var a_16 = tmp27_iterator.next_20eer_k$();
      drawClock(this, c, a_16);
    }
    var tmp28_iterator = this.g_1.bridges_1.iterator_jk1svi_k$();
    while (tmp28_iterator.hasNext_bitz1p_k$()) {
      var a_17 = tmp28_iterator.next_20eer_k$();
      if (!a_17.latched_1 ? a_17.out_1 > 0.0 : false) {
        drawClock$default(this, c, a_17.ch_1, (a_17.x0__1 + a_17.x1__1 | 0) / 2.0, (a_17.y0__1 + a_17.y1__1 | 0) / 2.0);
      }
    }
    var tmp29_iterator = this.g_1.seas_1.iterator_jk1svi_k$();
    while (tmp29_iterator.hasNext_bitz1p_k$()) {
      var a_18 = tmp29_iterator.next_20eer_k$();
      if (a_18.t_1 >= 0 ? a_18.left_1z407_k$() > 0.0 : false) {
        // Inline function 'kotlin.let' call
        // Inline function 'kotlin.contracts.contract' call
        var name_for_destructuring_parameter_0_fjsvno = _get_shore__bfbzek(a_18, this);
        var x_5 = name_for_destructuring_parameter_0_fjsvno.component1_7eebsc_k$();
        var y_1 = name_for_destructuring_parameter_0_fjsvno.component2_7eebsb_k$();
        var tmp_5;
        if (seen(this, x_5, y_1, 2.0)) {
          clock$default_0(this, c, a_18.left_1z407_k$(), a_18.hold_1, a_18.ch_1.color_1, px(this, x_5), px(this, y_1), 1.0);
          tmp_5 = Unit_instance;
        }
      }
    }
    var tmp30_iterator = this.g_1.twins_1.iterator_jk1svi_k$();
    while (tmp30_iterator.hasNext_bitz1p_k$()) {
      var a_19 = tmp30_iterator.next_20eer_k$();
      var tmp$ret$16;
      $l$block_2: {
        // Inline function 'kotlin.collections.any' call
        var this_0 = this.g_1.gates_1;
        var tmp_6;
        if (isInterface(this_0, Collection)) {
          tmp_6 = this_0.isEmpty_y1axqb_k$();
        } else {
          tmp_6 = false;
        }
        if (tmp_6) {
          tmp$ret$16 = false;
          break $l$block_2;
        }
        var tmp0_iterator = this_0.iterator_jk1svi_k$();
        while (tmp0_iterator.hasNext_bitz1p_k$()) {
          var element = tmp0_iterator.next_20eer_k$();
          // Inline function 'com.davidsnake.game.journey.Scene.draw.<anonymous>' call
          var tmp_7;
          var tmp_8;
          if (element.open_1 > 0.3) {
            // Inline function 'kotlin.math.abs' call
            var x_6 = a_19.seenX_1 - (element.x0__1 + element.x1__1 | 0) / 2.0;
            tmp_8 = Math.abs(x_6) < 1.6;
          } else {
            tmp_8 = false;
          }
          if (tmp_8) {
            // Inline function 'kotlin.math.abs' call
            var x_7 = a_19.seenY_1 - (element.y0__1 + element.y1__1 | 0) / 2.0;
            tmp_7 = Math.abs(x_7) < 1.6;
          } else {
            tmp_7 = false;
          }
          if (tmp_7) {
            tmp$ret$16 = true;
            break $l$block_2;
          }
        }
        tmp$ret$16 = false;
      }
      if (tmp$ret$16) {
        drawTwin(this, c, a_19, f);
      }
    }
    drawDavid$default(this, c, f);
    var tmp31_iterator = this.g_1.laps_1.iterator_jk1svi_k$();
    while (tmp31_iterator.hasNext_bitz1p_k$()) {
      var a_20 = tmp31_iterator.next_20eer_k$();
      drawLaps(this, c, a_20);
    }
    var tmp32_iterator = this.decor_1.iterator_jk1svi_k$();
    while (tmp32_iterator.hasNext_bitz1p_k$()) {
      var d_0 = tmp32_iterator.next_20eer_k$();
      if (d_0.top_1 ? !d_0.over_1 : false) {
        drawDecor(this, c, d_0);
      }
    }
    if (this.nightNow_1 > 0.01) {
      c.night$default_x0gdbm_k$(px(this, lerp_0(this, this.g_1.prevHeadX_1, this.g_1.headX_1, f)), px(this, lerp_0(this, this.g_1.prevHeadY_1, this.g_1.headY_1, f)), 187.2, this.nightNow_1 * 0.94);
      var tmp33_iterator = this.wires_1.iterator_jk1svi_k$();
      while (tmp33_iterator.hasNext_bitz1p_k$()) {
        var w_0 = tmp33_iterator.next_20eer_k$();
        var tmp34_safe_receiver = sourceOf(this, w_0);
        var tmp35_elvis_lhs = tmp34_safe_receiver == null ? null : tmp34_safe_receiver.get_on_kntnrs_k$();
        if (tmp35_elvis_lhs == null ? w_0.ch_1.get_on_kntnrs_k$() : tmp35_elvis_lhs) {
          drawWire(this, c, w_0);
        } else {
          glimmer(this, c, w_0, this.nightNow_1);
        }
      }
      var tmp36_iterator = this.g_1.sheep_1.iterator_jk1svi_k$();
      while (tmp36_iterator.hasNext_bitz1p_k$()) {
        var a_21 = tmp36_iterator.next_20eer_k$();
        var tmp_9;
        if (this.g_1.distance_jqckuj_k$(a_21.x_1, a_21.y_1) > 3.0) {
          // Inline function 'kotlin.math.sin' call
          var x_8 = this.clock_1 * 0.9 + a_21.homeX_1;
          tmp_9 = Math.sin(x_8) > -0.96;
        } else {
          tmp_9 = false;
        }
        if (tmp_9) {
          var inductionVariable_4 = -1;
          var last_1 = getProgressionLastElement(-1, 1, 2);
          if (inductionVariable_4 <= last_1)
            do {
              var side = inductionVariable_4;
              inductionVariable_4 = inductionVariable_4 + 2 | 0;
              var x_9 = px(this, a_21.x_1) + side * 7.0;
              var y_2 = px(this, a_21.y_1) - 3.0;
              c.disc_bwbyhn_k$(x_9, y_2, 5.5, Companion_getInstance_21().withAlpha_m188yu_k$(16774872, 0.92 * this.nightNow_1));
              c.disc_bwbyhn_k$(x_9 + 1.0, y_2 + 1.0, 2.4, Companion_getInstance_21().withAlpha_m188yu_k$(1052688, this.nightNow_1));
            }
             while (!(side === last_1));
        }
      }
      var tmp38_iterator = this.g_1.buttons_1.iterator_jk1svi_k$();
      while (tmp38_iterator.hasNext_bitz1p_k$()) {
        var b_11 = tmp38_iterator.next_20eer_k$();
        if (!b_11.on_1) {
          c.disc_bwbyhn_k$(px(this, b_11.get_midX_woqhcp_k$()), px(this, b_11.get_midY_woqhcq_k$()), 6.0, Companion_getInstance_21().withAlpha_m188yu_k$(Companion_getInstance_21().colorOf_guk6u8_k$(b_11.ch_1.color_1), 0.6 * this.nightNow_1));
        }
      }
      var tmp39_iterator = this.g_1.plates_1.iterator_jk1svi_k$();
      while (tmp39_iterator.hasNext_bitz1p_k$()) {
        var b_12 = tmp39_iterator.next_20eer_k$();
        if (!b_12.on_1) {
          c.ring_nb459k_k$(px(this, b_12.get_midX_woqhcp_k$()), px(this, b_12.get_midY_woqhcq_k$()), 10.0, 4.0, Companion_getInstance_21().withAlpha_m188yu_k$(Companion_getInstance_21().colorOf_guk6u8_k$(b_12.ch_1.color_1), 0.5 * this.nightNow_1));
        }
      }
      var tmp40_iterator = this.g_1.gates_1.iterator_jk1svi_k$();
      while (tmp40_iterator.hasNext_bitz1p_k$()) {
        var a_22 = tmp40_iterator.next_20eer_k$();
        if ((((!a_22.wall_1 ? !a_22.bare_1 : false) ? a_22.need_1 === 0 : false) ? !(a_22.ch_1 == null) : false) ? seen(this, (a_22.x0__1 + a_22.x1__1 | 0) / 2.0, (a_22.y0__1 + a_22.y1__1 | 0) / 2.0, 5.0) : false) {
          var inductionVariable_5 = 0;
          if (inductionVariable_5 <= 1)
            do {
              var side_0 = inductionVariable_5;
              inductionVariable_5 = inductionVariable_5 + 1 | 0;
              var x_10 = px(this, a_22.vertical_1 ? a_22.x0__1 : side_0 === 0 ? a_22.x0__1 - 1.0 : a_22.x1__1 + 1.0);
              var y_3 = px(this, !a_22.vertical_1 ? a_22.y0__1 : side_0 === 0 ? a_22.y0__1 - 1.0 : a_22.y1__1 + 1.0);
              c.ring_nb459k_k$(x_10, y_3, 11.0, 4.0, Companion_getInstance_21().withAlpha_m188yu_k$(Companion_getInstance_21().colorOf_guk6u8_k$(a_22.ch_1.color_1), (a_22.ch_1.get_on_kntnrs_k$() ? 0.85 : 0.5) * this.nightNow_1));
              if (a_22.not_1) {
                c.line_9t8458_k$(x_10 - 6.0, y_3, x_10 + 6.0, y_3, 4.0, Companion_getInstance_21().withAlpha_m188yu_k$(16777215, 0.6 * this.nightNow_1));
              }
            }
             while (inductionVariable_5 <= 1);
        }
      }
      var tmp42_iterator = this.g_1.gates_1.iterator_jk1svi_k$();
      while (tmp42_iterator.hasNext_bitz1p_k$()) {
        var a_23 = tmp42_iterator.next_20eer_k$();
        drawClock(this, c, a_23);
      }
      var tmp43_iterator = this.g_1.harps_1.iterator_jk1svi_k$();
      while (tmp43_iterator.hasNext_bitz1p_k$()) {
        var h_1 = tmp43_iterator.next_20eer_k$();
        if (!h_1.taken_1) {
          drawHarp(this, c, h_1, 0.75 * this.nightNow_1);
        }
      }
      var tmp44_iterator = this.g_1.lamps_1.iterator_jk1svi_k$();
      while (tmp44_iterator.hasNext_bitz1p_k$()) {
        var a_24 = tmp44_iterator.next_20eer_k$();
        if (a_24.lit_1) {
          drawLamp(this, c, a_24);
        }
      }
      var tmp45_iterator = this.g_1.sheep_1.iterator_jk1svi_k$();
      while (tmp45_iterator.hasNext_bitz1p_k$()) {
        var a_25 = tmp45_iterator.next_20eer_k$();
        if (this.g_1.distance_jqckuj_k$(a_25.x_1, a_25.y_1) < 2.0) {
          drawSheep(this, c, a_25);
        }
      }
      drawDavid(this, c, f, 2.2);
    }
    var tmp46_iterator = this.g_1.towers_1.iterator_jk1svi_k$();
    while (tmp46_iterator.hasNext_bitz1p_k$()) {
      var a_26 = tmp46_iterator.next_20eer_k$();
      drawTower(this, c, a_26);
    }
    var tmp47_iterator = this.decor_1.iterator_jk1svi_k$();
    while (tmp47_iterator.hasNext_bitz1p_k$()) {
      var d_1 = tmp47_iterator.next_20eer_k$();
      if (d_1.over_1) {
        drawDecor(this, c, d_1);
      }
    }
    var tmp48_iterator = this.g_1.sauls_1.iterator_jk1svi_k$();
    while (tmp48_iterator.hasNext_bitz1p_k$()) {
      var a_27 = tmp48_iterator.next_20eer_k$();
      drawSaul(this, c, a_27);
    }
    var tmp49_iterator = this.g_1.spears_1.iterator_jk1svi_k$();
    while (tmp49_iterator.hasNext_bitz1p_k$()) {
      var a_28 = tmp49_iterator.next_20eer_k$();
      drawSpear(this, c, a_28, f);
    }
    var tmp50_iterator = this.g_1.stones_1.iterator_jk1svi_k$();
    while (tmp50_iterator.hasNext_bitz1p_k$()) {
      var a_29 = tmp50_iterator.next_20eer_k$();
      drawStone(this, c, a_29, f);
    }
    if (this.g_1.get_stopped_twbk0s_k$()) {
      c.box_6fpasd_k$(px(this, this.l_1 - 1), px(this, this.t_1 - 1), (this.g_1.viewW_1 + 2) * 48, (this.g_1.viewH_1 + 2) * 48, 553637984);
    }
    var tmp51_iterator = this.waves_1.iterator_jk1svi_k$();
    while (tmp51_iterator.hasNext_bitz1p_k$()) {
      var w_1 = tmp51_iterator.next_20eer_k$();
      if (this.clock_1 >= w_1.born_1 ? seen(this, w_1.x_1, w_1.y_1, 6.0) : false) {
        var k = (this.clock_1 - w_1.born_1) / w_1.life_1;
        c.ring_nb459k_k$(px(this, w_1.x_1), px(this, w_1.y_1), (w_1.from_1 + (w_1.to_1 - w_1.from_1) * k * (2 - k)) * 48, w_1.width_1 * (1 - 0.6 * k), Companion_getInstance_21().withAlpha_m188yu_k$(w_1.color_1, 0.95 * (1 - k)));
      }
    }
    drawBits(this, c);
    drawFlights(this, c);
    c.restore_a1ykhu_k$();
    drawIris(this, c, width, height, s, f);
    drawTitle(this, c, width, height);
    drawCaption(this, c, width, height);
    switch (this.g_1.state_1.ordinal_1) {
      case 3:
        drawEnd(this, c, width, height);
        break;
      case 4:
        drawOver(this, c, width, height);
        break;
      default:
        drawCount(this, c, height);
        break;
    }
  };
  function Knob(id, group, en, he, std, min, max, step, unit, words, wordsHe) {
    min = min === VOID ? 0.0 : min;
    max = max === VOID ? 1.0 : max;
    step = step === VOID ? 1.0 : step;
    unit = unit === VOID ? '' : unit;
    words = words === VOID ? emptyList() : words;
    wordsHe = wordsHe === VOID ? emptyList() : wordsHe;
    this.id_1 = id;
    this.group_1 = group;
    this.en_1 = en;
    this.he_1 = he;
    this.std_1 = std;
    this.min_1 = min;
    this.max_1 = max;
    this.step_1 = step;
    this.unit_1 = unit;
    this.words_1 = words;
    this.wordsHe_1 = wordsHe;
  }
  protoOf(Knob).fit_wb6n6z_k$ = function (v) {
    var top = this.words_1.isEmpty_y1axqb_k$() ? this.max_1 : this.words_1.get_size_woubt6_k$() - 1.0;
    var low = this.words_1.isEmpty_y1axqb_k$() ? this.min_1 : 0.0;
    return round((coerceIn(v, low, top) - low) / this.step_1) * this.step_1 + low;
  };
  function Companion_22() {
    Companion_instance_22 = this;
    this.ALL_1 = 0;
    this.HALF_1 = 1;
    this.DEAD_1 = 2;
    this.STOP_1 = 3;
    this.NO_YES_1 = listOf_0(['No', 'Yes']);
    this.LO_KEN_1 = listOf_0(['\u05DC\u05D0', '\u05DB\u05DF']);
    this.KNOBS_1 = listOf_0([new Knob('time', 'view', 'A change of the view takes', '\u05DE\u05E2\u05D1\u05E8 \u05D4\u05DE\u05D1\u05D8 \u05E0\u05DE\u05E9\u05DA', 0.6, 0.1, 2.0, 0.1, 's'), new Knob('wait', 'view', 'The game waits meanwhile', '\u05D4\u05DE\u05E9\u05D7\u05E7 \u05DE\u05D7\u05DB\u05D4 \u05D1\u05D9\u05E0\u05EA\u05D9\u05D9\u05DD', 1.0, VOID, VOID, VOID, VOID, this.NO_YES_1, this.LO_KEN_1), new Knob('look', 'view', 'In a new room it waits for you', '\u05D1\u05D7\u05D3\u05E8 \u05D7\u05D3\u05E9 \u05D4\u05D5\u05D0 \u05DE\u05D7\u05DB\u05D4 \u05DC\u05DA', 1.0, VOID, VOID, VOID, VOID, this.NO_YES_1, this.LO_KEN_1), new Knob('again', 'rules', 'After a fall: back to', '\u05D0\u05D7\u05E8\u05D9 \u05E0\u05E4\u05D9\u05DC\u05D4 \u05D7\u05D5\u05D6\u05E8\u05D9\u05DD \u05D0\u05DC', 0.0, VOID, VOID, VOID, VOID, listOf_0(["The world's beginning", "The room's door"]), listOf_0(['\u05EA\u05D7\u05D9\u05DC\u05EA \u05D4\u05E2\u05D5\u05DC\u05DD', '\u05E4\u05EA\u05D7 \u05D4\u05D7\u05D3\u05E8'])), new Knob('wall', 'rules', 'Running into a wall', '\u05D4\u05EA\u05E0\u05D2\u05E9\u05D5\u05EA \u05D1\u05E7\u05D9\u05E8', 0.0, VOID, VOID, VOID, VOID, listOf_0(['All notes gone', 'Half of them', 'Deadly', 'Just stops him']), listOf_0(['\u05DB\u05DC \u05D4\u05EA\u05D5\u05D5\u05D9\u05DD \u05D0\u05D5\u05D1\u05D3\u05D9\u05DD', '\u05D7\u05E6\u05D9 \u05DE\u05D4\u05DD', '\u05E7\u05D8\u05DC\u05E0\u05D9', '\u05E8\u05E7 \u05E2\u05D5\u05E6\u05E8'])), new Knob('grace', 'rules', 'Time to turn away from a wall', '\u05D6\u05DE\u05DF \u05DC\u05E4\u05E0\u05D5\u05EA \u05DE\u05D4\u05E7\u05D9\u05E8', 0.25, 0.0, 0.8, 0.05, 's'), new Knob('bank', 'rules', 'So many notes turn into score', '\u05DB\u05DA \u05D4\u05E8\u05D1\u05D4 \u05EA\u05D5\u05D5\u05D9\u05DD \u05D4\u05D5\u05E4\u05DB\u05D9\u05DD \u05DC\u05E0\u05D9\u05E7\u05D5\u05D3', 15.0, 3.0, 40.0, 1.0), new Knob('keep', 'rules', '... and so many stay', '... \u05D5\u05DB\u05DA \u05D4\u05E8\u05D1\u05D4 \u05E0\u05E9\u05D0\u05E8\u05D9\u05DD', 2.0, 0.0, 10.0, 1.0), new Knob('first', 'rules', 'Score to begin with', '\u05E0\u05D9\u05E7\u05D5\u05D3 \u05D1\u05D4\u05EA\u05D7\u05DC\u05D4', 20.0, 0.0, 50.0, 5.0), new Knob('rise', 'rules', 'Notes after a fall, from the score', '\u05EA\u05D5\u05D5\u05D9\u05DD \u05D0\u05D7\u05E8\u05D9 \u05E0\u05E4\u05D9\u05DC\u05D4, \u05DE\u05D4\u05E0\u05D9\u05E7\u05D5\u05D3', 10.0, 0.0, 20.0, 1.0), new Knob('clock', 'rules', 'Countdowns', '\u05E1\u05E4\u05D9\u05E8\u05D5\u05EA \u05DC\u05D0\u05D7\u05D5\u05E8', 100.0, 80.0, 300.0, 10.0, '%'), new Knob('spears', 'rules', 'Spears', '\u05D7\u05E0\u05D9\u05EA\u05D5\u05EA', 100.0, 0.0, 300.0, 10.0, '%')]);
    var tmp = this;
    // Inline function 'kotlin.collections.associateBy' call
    var this_0 = this.KNOBS_1;
    var capacity = coerceAtLeast(mapCapacity(collectionSizeOrDefault(this_0, 10)), 16);
    // Inline function 'kotlin.collections.associateByTo' call
    var destination = LinkedHashMap_init_$Create$_0(capacity);
    var tmp0_iterator = this_0.iterator_jk1svi_k$();
    while (tmp0_iterator.hasNext_bitz1p_k$()) {
      var element = tmp0_iterator.next_20eer_k$();
      // Inline function 'com.davidsnake.game.journey.Companion.BY.<anonymous>' call
      var tmp$ret$0 = element.id_1;
      destination.put_4fpzoq_k$(tmp$ret$0, element);
    }
    tmp.BY_1 = destination;
    this.STANDARD_1 = new Settings(emptyMap());
  }
  protoOf(Companion_22).of_5gnbr7_k$ = function (text) {
    var m = HashMap_init_$Create$();
    var tmp0_iterator = split(text, charArrayOf([_Char___init__impl__6a9atx(32), _Char___init__impl__6a9atx(44)])).iterator_jk1svi_k$();
    $l$loop_0: while (tmp0_iterator.hasNext_bitz1p_k$()) {
      var w = tmp0_iterator.next_20eer_k$();
      var tmp1_elvis_lhs = this.BY_1.get_wei43m_k$(substringBefore(w, _Char___init__impl__6a9atx(61)));
      var tmp;
      if (tmp1_elvis_lhs == null) {
        continue $l$loop_0;
      } else {
        tmp = tmp1_elvis_lhs;
      }
      var k = tmp;
      var tmp2_elvis_lhs = toDoubleOrNull(substringAfter(w, _Char___init__impl__6a9atx(61), ''));
      var tmp_0;
      if (tmp2_elvis_lhs == null) {
        continue $l$loop_0;
      } else {
        tmp_0 = tmp2_elvis_lhs;
      }
      var v = tmp_0;
      // Inline function 'kotlin.collections.set' call
      var key = k.id_1;
      var value = k.fit_wb6n6z_k$(v);
      m.put_4fpzoq_k$(key, value);
    }
    return new Settings(m);
  };
  protoOf(Companion_22).short_bm3mgm_k$ = function (v) {
    var h = numberToInt(round(v * 100));
    var s = h < 0 ? '-' : '';
    var a = abs(h);
    return s + ((a % 100 | 0) === 0 ? '' + (a / 100 | 0) : '' + (a / 100 | 0) + '.' + trimEnd(padStart((a % 100 | 0).toString(), 2, _Char___init__impl__6a9atx(48)), charArrayOf([_Char___init__impl__6a9atx(48)])));
  };
  var Companion_instance_22;
  function Companion_getInstance_22() {
    if (Companion_instance_22 == null)
      new Companion_22();
    return Companion_instance_22;
  }
  function Settings$toString$lambda(this$0) {
    return function (it) {
      return it.id_1 + '=' + Companion_getInstance_22().short_bm3mgm_k$(this$0.get_6bo4tg_k$(it.id_1));
    };
  }
  function Settings(values) {
    Companion_getInstance_22();
    this.values_1 = values;
  }
  protoOf(Settings).get_6bo4tg_k$ = function (id) {
    var tmp0_elvis_lhs = this.values_1.get_wei43m_k$(id);
    return tmp0_elvis_lhs == null ? getValue(Companion_getInstance_22().BY_1, id).std_1 : tmp0_elvis_lhs;
  };
  protoOf(Settings).yes_xw0oj7_k$ = function (id) {
    return this.get_6bo4tg_k$(id) > 0.5;
  };
  protoOf(Settings).word_41z4k0_k$ = function (id) {
    return numberToInt(this.get_6bo4tg_k$(id));
  };
  protoOf(Settings).toString = function () {
    var tmp = Companion_getInstance_22().KNOBS_1;
    return joinToString_0(tmp, ' ', VOID, VOID, VOID, VOID, Settings$toString$lambda(this));
  };
  function Play(name, volume, rate, delay) {
    rate = rate === VOID ? 1.0 : rate;
    delay = delay === VOID ? 0.0 : delay;
    this.name_1 = name;
    this.volume_1 = volume;
    this.rate_1 = rate;
    this.delay_1 = delay;
  }
  function make($this, seconds, f) {
    var n = numberToInt(seconds * 22050);
    var tmp = 0;
    var tmp_0 = new Float32Array(n);
    while (tmp < n) {
      var tmp_1 = tmp;
      tmp_0[tmp_1] = f(tmp_1 / 22050.0, tmp_1);
      tmp = tmp + 1 | 0;
    }
    var a = tmp_0;
    // Inline function 'kotlin.math.min' call
    var fade = Math.min(n, 400);
    var inductionVariable = 0;
    if (inductionVariable < fade)
      do {
        var i = inductionVariable;
        inductionVariable = inductionVariable + 1 | 0;
        var tmp2_index0 = (n - 1 | 0) - i | 0;
        a[tmp2_index0] = a[tmp2_index0] * (i / fade);
      }
       while (inductionVariable < fade);
    var top = 0.001;
    var inductionVariable_0 = 0;
    var last = a.length;
    while (inductionVariable_0 < last) {
      var v = a[inductionVariable_0];
      inductionVariable_0 = inductionVariable_0 + 1 | 0;
      // Inline function 'kotlin.math.max' call
      var a_0 = top;
      var b = v < 0.0 ? -v : v;
      top = Math.max(a_0, b);
    }
    var inductionVariable_1 = 0;
    var last_0 = a.length - 1 | 0;
    if (inductionVariable_1 <= last_0)
      do {
        var i_0 = inductionVariable_1;
        inductionVariable_1 = inductionVariable_1 + 1 | 0;
        a[i_0] = a[i_0] / top * 0.9;
      }
       while (inductionVariable_1 <= last_0);
    return a;
  }
  function sine($this, f, t) {
    // Inline function 'kotlin.math.sin' call
    var x = 2 * get_PI() * f * t;
    return Math.sin(x);
  }
  function tone($this, degree) {
    // Inline function 'kotlin.floorDiv' call
    var q = degree / 7 | 0;
    if ((degree ^ 7) < 0 ? !(imul(q, 7) === degree) : false) {
      q = q - 1 | 0;
    }
    var o = q;
    // Inline function 'kotlin.math.pow' call
    // Inline function 'kotlin.mod' call
    var r = degree % 7 | 0;
    var tmp$ret$1 = r + (7 & ((r ^ 7) & (r | (-r | 0))) >> 31) | 0;
    var x = ($this.SCALE_1[tmp$ret$1] + imul(12, o) | 0) / 12.0;
    return Math.pow(2.0, x);
  }
  function strum($this, from, steps, gap, vol) {
    // Inline function 'kotlin.collections.mapIndexed' call
    // Inline function 'kotlin.collections.mapIndexedTo' call
    var destination = ArrayList_init_$Create$_0(steps.length);
    var index = 0;
    var inductionVariable = 0;
    var last = steps.length;
    while (inductionVariable < last) {
      var item = steps[inductionVariable];
      inductionVariable = inductionVariable + 1 | 0;
      // Inline function 'com.davidsnake.game.journey.Sounds.strum.<anonymous>' call
      var tmp1 = index;
      index = tmp1 + 1 | 0;
      var tmp$ret$0 = new Play('pluck', vol, tone(Sounds_getInstance(), from + item | 0), tmp1 * gap);
      destination.add_utx5q5_k$(tmp$ret$0);
    }
    return destination;
  }
  function samples$noise(lp, r, k) {
    lp._v = lp._v + k * (r.nextDouble_s2xvfg_k$() * 2 - 1 - lp._v);
    return lp._v;
  }
  function Sounds$samples$lambda($loop, $at, $frac, $prev) {
    return function (t, _anonymous_parameter_1__qggqgd) {
      var a = $loop[$at._v];
      var b = $loop[($at._v + 1 | 0) % $loop.length | 0];
      var v = a * (1 - $frac) + b * $frac;
      var y = 0.997 * (0.52 * v + 0.48 * $prev._v);
      $prev._v = v;
      $loop[$at._v] = y;
      $at._v = ($at._v + 1 | 0) % $loop.length | 0;
      // Inline function 'kotlin.math.min' call
      var b_0 = t * 600;
      return y * Math.min(1.0, b_0);
    };
  }
  function Sounds$samples$lambda_0($lp, $r) {
    return function (t, _anonymous_parameter_1__qggqgd) {
      var tmp = samples$noise($lp, $r, 0.6);
      // Inline function 'kotlin.math.exp' call
      var x = -t * 220;
      var tmp_0 = tmp * Math.exp(x);
      var tmp_1 = 0.4 * sine(Sounds_getInstance(), 1500.0, t);
      // Inline function 'kotlin.math.exp' call
      var x_0 = -t * 260;
      return tmp_0 + tmp_1 * Math.exp(x_0);
    };
  }
  function Sounds$samples$lambda_1($lp, $r) {
    return function (t, _anonymous_parameter_1__qggqgd) {
      var tmp = samples$noise($lp, $r, 0.7);
      // Inline function 'kotlin.math.exp' call
      var x = -t * 130;
      var tmp_0 = tmp * Math.exp(x);
      var tmp_1 = 0.7 * sine(Sounds_getInstance(), 165 - 240 * t, t);
      // Inline function 'kotlin.math.exp' call
      var x_0 = -t * 28;
      var tmp_2 = tmp_0 + tmp_1 * Math.exp(x_0);
      var tmp_3 = 0.8 * sine(Sounds_getInstance(), 520 - 500 * t, t);
      // Inline function 'kotlin.math.exp' call
      var x_1 = -t * 45;
      return tmp_2 + tmp_3 * Math.exp(x_1);
    };
  }
  function Sounds$samples$lambda_2($lp, $r) {
    return function (t, _anonymous_parameter_1__qggqgd) {
      var tmp = samples$noise($lp, $r, 0.16) * 2.4 + 0.25 * sine(Sounds_getInstance(), 52.0, t);
      // Inline function 'kotlin.math.min' call
      var b = t * 14;
      var tmp_0 = tmp * Math.min(1.0, b);
      // Inline function 'kotlin.math.exp' call
      var x = -t * 2.6;
      return tmp_0 * Math.exp(x) * (0.75 + 0.25 * sine(Sounds_getInstance(), 17.0, t));
    };
  }
  function Sounds$samples$lambda_3($lp, $r) {
    return function (t, _anonymous_parameter_1__qggqgd) {
      var tmp = samples$noise($lp, $r, 0.3);
      // Inline function 'kotlin.math.exp' call
      var x = -t * 45;
      var tmp_0 = tmp * Math.exp(x);
      var tmp_1 = 0.8 * sine(Sounds_getInstance(), 95 - 110 * t, t);
      // Inline function 'kotlin.math.exp' call
      var x_0 = -t * 18;
      var tmp_2 = tmp_0 + tmp_1 * Math.exp(x_0);
      var tmp_3 = 0.7 * sine(Sounds_getInstance(), 330 - 420 * t, t);
      // Inline function 'kotlin.math.exp' call
      var x_1 = -t * 26;
      return tmp_2 + tmp_3 * Math.exp(x_1);
    };
  }
  function Sounds$samples$lambda_4(t, _anonymous_parameter_1__qggqgd) {
    var tmp = sine(Sounds_getInstance(), 360 + 2600 * t, t);
    // Inline function 'kotlin.math.exp' call
    var x = -t * 32;
    return tmp * Math.exp(x);
  }
  function Sounds$samples$lambda_5($lp, $r) {
    return function (t, _anonymous_parameter_1__qggqgd) {
      var tmp = (t * (62 + 160 * t) % 1.0 * 2 - 1) * samples$noise($lp, $r, 0.8);
      // Inline function 'kotlin.math.min' call
      var b = t * 30;
      var tmp_0 = tmp * Math.min(1.0, b);
      // Inline function 'kotlin.math.exp' call
      var x = -t * 9;
      return tmp_0 * Math.exp(x);
    };
  }
  function Sounds$samples$lambda_6($lp, $r) {
    return function (t, _anonymous_parameter_1__qggqgd) {
      var tmp = samples$noise($lp, $r, 0.1 + 1.2 * t);
      // Inline function 'kotlin.math.pow' call
      // Inline function 'kotlin.math.sin' call
      var tmp_0 = get_PI();
      // Inline function 'kotlin.math.min' call
      var b = t / 0.3;
      var x = tmp_0 * Math.min(1.0, b);
      var this_0 = Math.sin(x);
      return tmp * Math.pow(this_0, 1.5);
    };
  }
  function Sounds$samples$lambda_7($lp, $r) {
    return function (t, _anonymous_parameter_1__qggqgd) {
      var tmp = samples$noise($lp, $r, 0.5);
      // Inline function 'kotlin.math.exp' call
      var x = -t * 90;
      var tmp_0 = tmp * Math.exp(x);
      var tmp_1 = 0.5 * sine(Sounds_getInstance(), 118.0, t);
      // Inline function 'kotlin.math.exp' call
      var x_0 = -t * 11;
      var tmp_2 = tmp_0 + tmp_1 * Math.exp(x_0);
      var tmp_3 = 0.6 * sine(Sounds_getInstance(), 354.0, t) * (0.6 + 0.4 * sine(Sounds_getInstance(), 23.0, t));
      // Inline function 'kotlin.math.exp' call
      var x_1 = -t * 13;
      return tmp_2 + tmp_3 * Math.exp(x_1);
    };
  }
  function Sounds$samples$lambda_8(t, _anonymous_parameter_1__qggqgd) {
    var tmp = 0.8 * sine(Sounds_getInstance(), 196.0, t);
    // Inline function 'kotlin.math.exp' call
    var x = -t * 1.5;
    var tmp_0 = tmp * Math.exp(x);
    var tmp_1 = 0.7 * sine(Sounds_getInstance(), 271.0, t);
    // Inline function 'kotlin.math.exp' call
    var x_0 = -t * 1.9;
    var tmp_2 = tmp_0 + tmp_1 * Math.exp(x_0);
    var tmp_3 = 0.7 * sine(Sounds_getInstance(), 408.0, t);
    // Inline function 'kotlin.math.exp' call
    var x_1 = -t * 2.4;
    var tmp_4 = tmp_2 + tmp_3 * Math.exp(x_1);
    var tmp_5 = 0.55 * sine(Sounds_getInstance(), 537.0, t);
    // Inline function 'kotlin.math.exp' call
    var x_2 = -t * 3.0;
    var tmp_6 = tmp_4 + tmp_5 * Math.exp(x_2);
    var tmp_7 = 0.45 * sine(Sounds_getInstance(), 702.0, t);
    // Inline function 'kotlin.math.exp' call
    var x_3 = -t * 4;
    return tmp_6 + tmp_7 * Math.exp(x_3);
  }
  function Sounds$samples$lambda_9(t, _anonymous_parameter_1__qggqgd) {
    var tmp = sine(Sounds_getInstance(), 1046.5, t);
    // Inline function 'kotlin.math.exp' call
    var x = -t * 4;
    var tmp_0 = tmp * Math.exp(x);
    var tmp_1 = 0.45 * sine(Sounds_getInstance(), 2101.372, t);
    // Inline function 'kotlin.math.exp' call
    var x_0 = -t * 6;
    var tmp_2 = tmp_0 + tmp_1 * Math.exp(x_0);
    var tmp_3 = 0.2 * sine(Sounds_getInstance(), 3170.39, t);
    // Inline function 'kotlin.math.exp' call
    var x_1 = -t * 9;
    return tmp_2 + tmp_3 * Math.exp(x_1);
  }
  function Sounds$samples$lambda_10($ph, $b1, $b2) {
    return function (t, _anonymous_parameter_1__qggqgd) {
      var f = 330 + 40 * t + 26 * sine(Sounds_getInstance(), 9.5, t);
      $ph._v = ($ph._v + f / 22050) % 1.0;
      var saw = $ph._v * 2 - 1;
      var w = 2 * get_PI() * 1100 / 22050;
      // Inline function 'kotlin.math.cos' call
      var v = saw + 1.86 * Math.cos(w) * $b1._v - 0.865 * $b2._v;
      $b2._v = $b1._v;
      $b1._v = v;
      // Inline function 'kotlin.math.min' call
      var b = t * 25;
      var tmp = v * Math.min(1.0, b);
      // Inline function 'kotlin.math.min' call
      var b_0 = (0.55 - t) * 9;
      return tmp * Math.min(1.0, b_0) * (0.7 + 0.3 * sine(Sounds_getInstance(), 9.5, t));
    };
  }
  function Sounds$samples$lambda_11($lp, $r) {
    return function (t, _anonymous_parameter_1__qggqgd) {
      var tmp = samples$noise($lp, $r, 0.9);
      // Inline function 'kotlin.math.exp' call
      var x = -t * 160;
      var tmp_0 = tmp * Math.exp(x);
      var tmp_1 = 0.6 * sine(Sounds_getInstance(), 420 - 900 * t, t);
      // Inline function 'kotlin.math.exp' call
      var x_0 = -t * 20;
      return tmp_0 + tmp_1 * Math.exp(x_0);
    };
  }
  function Sounds$samples$lambda_12($lp, $r) {
    return function (t, _anonymous_parameter_1__qggqgd) {
      // Inline function 'kotlin.math.sin' call
      var x = get_PI() * t / 2.6;
      var tmp$ret$0 = Math.sin(x);
      var tmp = samples$noise($lp, $r, 0.05 + 0.1 * tmp$ret$0);
      // Inline function 'kotlin.math.pow' call
      // Inline function 'kotlin.math.sin' call
      var x_0 = get_PI() * t / 2.6;
      var this_0 = Math.sin(x_0);
      return tmp * Math.pow(this_0, 1.3);
    };
  }
  function Sounds$samples$lambda_13(t, _anonymous_parameter_1__qggqgd) {
    var tmp = sine(Sounds_getInstance(), 300 + 900 * t + 20 * sine(Sounds_getInstance(), 14.0, t), t);
    // Inline function 'kotlin.math.sin' call
    var x = get_PI() * t / 0.5;
    return tmp * Math.sin(x);
  }
  function Sounds$samples$lambda_14($ph, $lp, $r) {
    return function (t, _anonymous_parameter_1__qggqgd) {
      // Inline function 'kotlin.math.min' call
      // Inline function 'kotlin.math.max' call
      var b = (t - 0.32) / 0.07;
      var b_0 = Math.max(0.0, b);
      var up = Math.min(1.0, b_0);
      $ph._v = $ph._v + (220 + 110 * up + 3 * sine(Sounds_getInstance(), 6.0, t)) / 22050;
      var a = 2 * get_PI() * $ph._v;
      // Inline function 'kotlin.math.sin' call
      var tmp = Math.sin(a);
      // Inline function 'kotlin.math.sin' call
      var x = 2 * a;
      var tmp_0 = tmp + 0.6 * Math.sin(x);
      // Inline function 'kotlin.math.sin' call
      var x_0 = 3 * a;
      var tmp_1 = tmp_0 + 0.42 * Math.sin(x_0);
      // Inline function 'kotlin.math.sin' call
      var x_1 = 4 * a;
      var tmp_2 = tmp_1 + 0.25 * Math.sin(x_1);
      // Inline function 'kotlin.math.sin' call
      var x_2 = 5 * a;
      var tmp_3 = tmp_2 + 0.16 * Math.sin(x_2) + 0.12 * samples$noise($lp, $r, 0.5);
      // Inline function 'kotlin.math.min' call
      var b_1 = t * 18;
      var tmp_4 = tmp_3 * Math.min(1.0, b_1);
      // Inline function 'kotlin.math.min' call
      var b_2 = (1.25 - t) * 4;
      return tmp_4 * Math.min(1.0, b_2) * (0.8 + 0.2 * up);
    };
  }
  function Sounds$samples$lambda_15($lp, $r) {
    return function (t, _anonymous_parameter_1__qggqgd) {
      var tmp = samples$noise($lp, $r, 0.4);
      // Inline function 'kotlin.math.exp' call
      var x = -t * 80;
      var tmp_0 = tmp * Math.exp(x);
      var tmp_1 = 0.8 * sine(Sounds_getInstance(), 310.0, t);
      // Inline function 'kotlin.math.exp' call
      var x_0 = -t * 42;
      return tmp_0 + tmp_1 * Math.exp(x_0);
    };
  }
  function Sounds() {
    Sounds_instance = this;
    this.RATE_1 = 22050;
    this.NAMES_1 = listOf_0(['pluck', 'tick', 'click', 'rumble', 'thud', 'pop', 'creak', 'whoosh', 'stick', 'gong', 'bell', 'bleat', 'snap', 'wave', 'sweep', 'wood', 'horn']);
    var tmp = this;
    // Inline function 'kotlin.intArrayOf' call
    tmp.SCALE_1 = new Int32Array([0, 1, 4, 5, 7, 8, 10]);
  }
  protoOf(Sounds).samples_hryaen_k$ = function (name) {
    var tmp = imul(name.length, 31);
    // Inline function 'kotlin.code' call
    var this_0 = charSequenceGet(name, 0);
    var tmp$ret$0 = Char__toInt_impl_vasixd(this_0);
    var r = Random_0(tmp + tmp$ret$0 | 0);
    var lp = {_v: 0.0};
    var tmp_0;
    switch (name) {
      case 'pluck':
        var period = 66.89318326608623;
        var n = numberToInt(period);
        var frac = period - n;
        var loop = new Float64Array(n + 1 | 0);
        var soft = 0.0;
        var inductionVariable = 0;
        var last = loop.length - 1 | 0;
        if (inductionVariable <= last)
          do {
            var i = inductionVariable;
            inductionVariable = inductionVariable + 1 | 0;
            soft = soft + 0.55 * (r.nextDouble_s2xvfg_k$() * 2 - 1 - soft);
            loop[i] = soft;
          }
           while (inductionVariable <= last);
        var mean = average(loop);
        var inductionVariable_0 = 0;
        var last_0 = loop.length - 1 | 0;
        if (inductionVariable_0 <= last_0)
          do {
            var i_0 = inductionVariable_0;
            inductionVariable_0 = inductionVariable_0 + 1 | 0;
            loop[i_0] = loop[i_0] - mean;
          }
           while (inductionVariable_0 <= last_0);
        var at = {_v: 0};
        var prev = {_v: 0.0};
        tmp_0 = make(this, 1.6, Sounds$samples$lambda(loop, at, frac, prev));
        break;
      case 'tick':
        tmp_0 = make(this, 0.03, Sounds$samples$lambda_0(lp, r));
        break;
      case 'click':
        tmp_0 = make(this, 0.22, Sounds$samples$lambda_1(lp, r));
        break;
      case 'rumble':
        tmp_0 = make(this, 0.62, Sounds$samples$lambda_2(lp, r));
        break;
      case 'thud':
        tmp_0 = make(this, 0.28, Sounds$samples$lambda_3(lp, r));
        break;
      case 'pop':
        tmp_0 = make(this, 0.12, Sounds$samples$lambda_4);
        break;
      case 'creak':
        tmp_0 = make(this, 0.24, Sounds$samples$lambda_5(lp, r));
        break;
      case 'whoosh':
        tmp_0 = make(this, 0.3, Sounds$samples$lambda_6(lp, r));
        break;
      case 'stick':
        tmp_0 = make(this, 0.42, Sounds$samples$lambda_7(lp, r));
        break;
      case 'gong':
        tmp_0 = make(this, 2.4, Sounds$samples$lambda_8);
        break;
      case 'bell':
        tmp_0 = make(this, 1.1, Sounds$samples$lambda_9);
        break;
      case 'bleat':
        var ph = {_v: 0.0};
        var b1 = {_v: 0.0};
        var b2 = {_v: 0.0};
        tmp_0 = make(this, 0.55, Sounds$samples$lambda_10(ph, b1, b2));
        break;
      case 'snap':
        tmp_0 = make(this, 0.3, Sounds$samples$lambda_11(lp, r));
        break;
      case 'wave':
        tmp_0 = make(this, 2.6, Sounds$samples$lambda_12(lp, r));
        break;
      case 'sweep':
        tmp_0 = make(this, 0.5, Sounds$samples$lambda_13);
        break;
      case 'horn':
        var ph_0 = {_v: 0.0};
        tmp_0 = make(this, 1.25, Sounds$samples$lambda_14(ph_0, lp, r));
        break;
      default:
        tmp_0 = make(this, 0.12, Sounds$samples$lambda_15(lp, r));
        break;
    }
    return tmp_0;
  };
  protoOf(Sounds).of_3rb6xu_k$ = function (e, d) {
    // Inline function 'kotlin.math.max' call
    var b = 1 - d / 22;
    var near = Math.max(0.0, b);
    var tmp;
    switch (e.kind_1) {
      case 'turn':
        tmp = listOf(new Play('tick', 0.1));
        break;
      case 'harp':
        // Inline function 'kotlin.mod' call

        var r = (e.n_1 - 1 | 0) % 7 | 0;
        var tmp_0 = (r + (7 & ((r ^ 7) & (r | (-r | 0))) >> 31) | 0) - 1 | 0;
        // Inline function 'kotlin.intArrayOf' call

        var tmp$ret$2 = new Int32Array([0, 2, 4]);
        tmp = strum(this, tmp_0, tmp$ret$2, 0.07, 0.75);
        break;
      case 'socket':
        tmp = listOf(new Play('bell', 0.4, 0.6 * tone(this, e.n_1 - 1 | 0)));
        break;
      case 'button':
        tmp = listOf_0([new Play('click', 1.0), new Play('wood', 0.5, 1.4)]);
        break;
      case 'buttonUp':
        // Inline function 'kotlin.math.max' call

        var tmp$ret$3 = Math.max(0.3, near);
        tmp = listOf(new Play('click', 0.8 * tmp$ret$3, 0.6));
        break;
      case 'clock':
        tmp = listOf(new Play('wood', e.n_1 <= 6 ? 0.55 : 0.3, e.n_1 <= 6 ? (e.n_1 % 2 | 0) === 0 ? 1.9 : 1.7 : (e.n_1 % 4 | 0) === 0 ? 1.45 : 1.25));
        break;
      case 'kept':
        tmp = listOf_0([new Play('click', 0.9, 0.75), new Play('wood', 0.8, 1.15, 0.05), new Play('bell', 0.22, 1.35, 0.07)]);
        break;
      case 'knot':
        tmp = listOf_0([new Play('wood', 0.5, 0.7), new Play('wood', 0.4, 0.6, 0.07)]);
        break;
      case 'passed':
        // Inline function 'kotlin.intArrayOf' call

        var tmp$ret$4 = new Int32Array([0, 2, 4]);
        tmp = strum(this, 2, tmp$ret$4, 0.06, 0.45);
        break;
      case 'bump':
        var tmp_1 = listOf_0([new Play('thud', 1.0, 0.9), new Play('wood', 0.8, 0.7)]);
        var tmp_2;
        if (e.n_1 > 0) {
          // Inline function 'kotlin.intArrayOf' call
          var tmp$ret$5 = new Int32Array([0, -1, -2, -4]);
          tmp_2 = strum(this, 6, tmp$ret$5, 0.05, 0.6);
        } else {
          tmp_2 = emptyList();
        }

        tmp = plus(tmp_1, tmp_2);
        break;
      case 'plateOn':
        tmp = listOf(new Play('click', 0.9 * near, 0.8));
        break;
      case 'plateOff':
        tmp = listOf(new Play('click', 0.7 * near, 0.62));
        break;
      case 'gateOpen':
        var tmp_3;
        if (e.tag_1 === 'gold') {
          var tmp_4 = listOf(new Play('rumble', 1.0, 0.8, 0.05));
          // Inline function 'kotlin.intArrayOf' call
          var tmp$ret$6 = new Int32Array([0, 2, 4, 7, 9]);
          tmp_3 = plus(tmp_4, strum(this, 0, tmp$ret$6, 0.09, 0.8));
        } else {
          // Inline function 'kotlin.math.max' call
          var tmp$ret$7 = Math.max(0.35, near);
          tmp_3 = listOf(new Play('rumble', 0.9 * tmp$ret$7, 1.0, 0.12));
        }

        tmp = tmp_3;
        break;
      case 'gateShut':
        tmp = listOf_0([new Play('rumble', 0.5 * near, 1.25), new Play('thud', 0.8 * near, 1.0, 0.2)]);
        break;
      case 'plank':
        tmp = listOf(new Play('wood', 0.8 * near, 0.9 + 0.05 * e.n_1));
        break;
      case 'lamp':
        // Inline function 'kotlin.intArrayOf' call

        var tmp$ret$8 = new Int32Array([0, 4, 7]);
        tmp = strum(this, 0, tmp$ret$8, 0.1, 0.5);
        break;
      case 'saul':
        tmp = listOf(new Play('pop', 0.35 * near));
        break;
      case 'aim':
        tmp = listOf(new Play('creak', 0.4 * near));
        break;
      case 'throw':
        tmp = listOf(new Play('whoosh', 0.75 * near));
        break;
      case 'stick':
        tmp = listOf(new Play('stick', 0.65 * near));
        break;
      case 'splash':
        tmp = e.tag_1 === 'boat' ? listOf(new Play('wave', 0.3 * near, 2.0)) : emptyList();
        break;
      case 'hurt':
        var tmp_5 = listOf(new Play('thud', 0.9));
        // Inline function 'kotlin.intArrayOf' call

        var tmp$ret$9 = new Int32Array([0, -1, -2]);
        tmp = plus(tmp_5, strum(this, 6, tmp$ret$9, 0.05, 0.6));
        break;
      case 'cut':
        tmp = listOf(new Play('snap', 0.7));
        break;
      case 'fall':
        var tmp_6 = listOf(new Play('thud', 1.0, 0.8));
        // Inline function 'kotlin.intArrayOf' call

        var tmp$ret$10 = new Int32Array([0, -1, -3, -4, -6]);
        tmp = plus(tmp_6, strum(this, 5, tmp$ret$10, 0.12, 0.7));
        break;
      case 'swept':
        var tmp_7 = listOf(new Play('wave', 1.0, 1.5));
        // Inline function 'kotlin.intArrayOf' call

        var tmp$ret$11 = new Int32Array([0, -1, -3, -4, -6]);
        tmp = plus(tmp_7, strum(this, 5, tmp$ret$11, 0.12, 0.6));
        break;
      case 'up':
        // Inline function 'kotlin.intArrayOf' call

        var tmp$ret$12 = new Int32Array([0, 2, 4]);
        tmp = strum(this, 0, tmp$ret$12, 0.08, 0.5);
        break;
      case 'bleat':
        tmp = listOf(new Play('bleat', 0.5 * near));
        break;
      case 'gong':
        tmp = listOf(new Play('gong', 1.0));
        break;
      case 'cutRope':
        tmp = listOf_0([new Play('snap', 0.9), new Play('creak', 0.7, 0.6, 0.06), new Play('whoosh', 0.5, 0.6, 0.25), new Play('thud', 1.0, 0.65, 0.55), new Play('wave', 0.6, 1.7, 0.56)]);
        break;
      case 'star':
        tmp = listOf(new Play('bell', 0.45, tone(this, e.n_1 - 1 | 0)));
        break;
      case 'starOff':
        tmp = listOf(new Play('bell', 0.15, 0.5));
        break;
      case 'portal':
        tmp = listOf(new Play('sweep', 0.35));
        break;
      case 'portalOut':
        tmp = listOf_0([new Play('bell', 0.3, 1.5), new Play('whoosh', 0.35, 1.5)]);
        break;
      case 'stoneOut':
        tmp = listOf(new Play('sweep', 0.25 * near, 1.6));
        break;
      case 'home':
        tmp = listOf(new Play('whoosh', 0.35 * near, 1.7));
        break;
      case 'sling':
        tmp = listOf_0([new Play('snap', 0.6, 1.2), new Play('whoosh', 0.8, 1.35, 0.03)]);
        break;
      case 'clack':
        tmp = listOf_0([new Play('click', 0.9 * near, 1.5), new Play('wood', 0.6 * near, 1.2, 0.03)]);
        break;
      case 'wool':
        tmp = listOf(new Play('thud', 0.5 * near, 1.5));
        break;
      case 'clang':
        tmp = e.tag_1 === 'armour' ? listOf_0([new Play('gong', 0.5 * near, 2.2), new Play('click', 0.9 * near, 0.7)]) : listOf_0([new Play('wood', 1.0 * near, 0.8), new Play('wood', 0.9 * near, 0.8, 0.13), new Play('click', 0.7 * near, 0.7)]);
        break;
      case 'reels':
        tmp = listOf_0([new Play('gong', 0.8, 1.7), new Play('thud', 1.0, 0.75), new Play('bell', 0.35, 1.2 + 0.2 * e.n_1, 0.1)]);
        break;
      case 'felled':
        tmp = listOf_0([new Play('horn', 1.0, 1.0), new Play('rumble', 1.0, 0.8, 0.45), new Play('thud', 1.0, 0.6, 0.6)]);
        break;
      case 'dazed':
        var tmp_8 = listOf_0([new Play('wood', 0.9, 0.8), new Play('thud', 0.7)]);
        // Inline function 'kotlin.collections.map' call

        var this_0 = numberRangeToNumber(0, 4);
        // Inline function 'kotlin.collections.mapTo' call

        var destination = ArrayList_init_$Create$_0(collectionSizeOrDefault(this_0, 10));
        var tmp0_iterator = this_0.iterator_jk1svi_k$();
        while (tmp0_iterator.hasNext_bitz1p_k$()) {
          var item = tmp0_iterator.next_20eer_k$();
          // Inline function 'com.davidsnake.game.journey.Sounds.of.<anonymous>' call
          var tmp$ret$13 = new Play('bell', 0.25, 1.6 + 0.25 * (item % 2 | 0), 0.15 + item * 0.16);
          destination.add_utx5q5_k$(tmp$ret$13);
        }

        tmp = plus(tmp_8, destination);
        break;
      case 'sun':
        // Inline function 'kotlin.intArrayOf' call

        var tmp$ret$16 = new Int32Array([0, 2, 4, 7, 9, 11]);
        tmp = plus(strum(this, 4, tmp$ret$16, 0.07, 0.5), listOf_0([new Play('bell', 0.6, 0.75), new Play('bell', 0.4, 1.5, 0.3)]));
        break;
      case 'lap':
        tmp = listOf_0([new Play('horn', 0.9, 0.9 + 0.04 * e.n_1), new Play('rumble', 0.5 + 0.06 * e.n_1, 0.9, 0.5)]);
        break;
      case 'look':
        // Inline function 'kotlin.intArrayOf' call

        var tmp$ret$17 = new Int32Array([0, 4]);
        tmp = strum(this, 0, tmp$ret$17, 0.12, 0.22);
        break;
      case 'bank':
        // Inline function 'kotlin.intArrayOf' call

        var tmp$ret$18 = new Int32Array([0, 2, 4, 7, 9, 11, 14]);
        tmp = plus(strum(this, 0, tmp$ret$18, 0.075, 0.55), listOf_0([new Play('bell', 0.5, 1.0, 0.55), new Play('bell', 0.4, 1.5, 0.7)]));
        break;
      case 'over':
        var tmp_9 = listOf(new Play('gong', 0.7, 0.6));
        // Inline function 'kotlin.intArrayOf' call

        var tmp$ret$19 = new Int32Array([0, -1, -2, -4, -7]);
        tmp = plus(tmp_9, strum(this, 4, tmp$ret$19, 0.24, 0.6));
        break;
      case 'harpBack':
        tmp = listOf(new Play('pluck', 0.12 * near, 2.0));
        break;
      case 'seaOpen':
        // Inline function 'kotlin.let' call

        // Inline function 'kotlin.math.min' call

        var b_0 = 1.5 * near;
        // Inline function 'kotlin.contracts.contract' call

        // Inline function 'com.davidsnake.game.journey.Sounds.of.<anonymous>' call

        var it = Math.min(1.0, b_0);
        tmp = listOf_0([new Play('wave', it), new Play('rumble', 0.8 * it, 0.6)]);
        break;
      case 'seaShut':
        tmp = listOf(new Play('wave', 0.5 * near));
        break;
      case 'crown':
        // Inline function 'kotlin.intArrayOf' call

        var tmp$ret$23 = new Int32Array([0, 2, 4, 7, 4, 7, 9, 11, 14]);
        tmp = strum(this, 0, tmp$ret$23, 0.13, 0.9);
        break;
      default:
        tmp = emptyList();
        break;
    }
    return tmp;
  };
  var Sounds_instance;
  function Sounds_getInstance() {
    if (Sounds_instance == null)
      new Sounds();
    return Sounds_instance;
  }
  function Event(kind, x, y, tag, n) {
    tag = tag === VOID ? '' : tag;
    n = n === VOID ? 0 : n;
    this.kind_1 = kind;
    this.x_1 = x;
    this.y_1 = y;
    this.tag_1 = tag;
    this.n_1 = n;
  }
  function Channel(name) {
    this.name_1 = name;
    var tmp = this;
    // Inline function 'kotlin.text.trimEnd' call
    var this_0 = substringBefore(this.name_1, _Char___init__impl__6a9atx(43));
    var tmp$ret$1;
    $l$block: {
      // Inline function 'kotlin.text.trimEnd' call
      var this_1 = isCharSequence(this_0) ? this_0 : THROW_CCE();
      var inductionVariable = charSequenceLength(this_1) - 1 | 0;
      if (0 <= inductionVariable)
        do {
          var index = inductionVariable;
          inductionVariable = inductionVariable + -1 | 0;
          // Inline function 'com.davidsnake.game.journey.Channel.color.<anonymous>' call
          var it = charSequenceGet(this_1, index);
          if (!isDigit(it)) {
            tmp$ret$1 = charSequenceSubSequence(this_1, 0, index + 1 | 0);
            break $l$block;
          }
        }
         while (0 <= inductionVariable);
      tmp$ret$1 = '';
    }
    tmp.color_1 = toString_1(tmp$ret$1);
    this.sources_1 = ArrayList_init_$Create$();
    this.groups_1 = emptyList();
  }
  protoOf(Channel).get_on_kntnrs_k$ = function () {
    var tmp;
    if (this.groups_1.isEmpty_y1axqb_k$()) {
      var tmp_0;
      // Inline function 'kotlin.collections.isNotEmpty' call
      if (!this.sources_1.isEmpty_y1axqb_k$()) {
        var tmp$ret$1;
        $l$block_0: {
          // Inline function 'kotlin.collections.all' call
          var this_0 = this.sources_1;
          var tmp_1;
          if (isInterface(this_0, Collection)) {
            tmp_1 = this_0.isEmpty_y1axqb_k$();
          } else {
            tmp_1 = false;
          }
          if (tmp_1) {
            tmp$ret$1 = true;
            break $l$block_0;
          }
          var tmp0_iterator = this_0.iterator_jk1svi_k$();
          while (tmp0_iterator.hasNext_bitz1p_k$()) {
            var element = tmp0_iterator.next_20eer_k$();
            // Inline function 'com.davidsnake.game.journey.Channel.<get-on>.<anonymous>' call
            if (!element.get_on_kntnrs_k$()) {
              tmp$ret$1 = false;
              break $l$block_0;
            }
          }
          tmp$ret$1 = true;
        }
        tmp_0 = tmp$ret$1;
      } else {
        tmp_0 = false;
      }
      tmp = tmp_0;
    } else {
      var tmp$ret$3;
      $l$block_2: {
        // Inline function 'kotlin.collections.all' call
        var this_1 = this.groups_1;
        var tmp_2;
        if (isInterface(this_1, Collection)) {
          tmp_2 = this_1.isEmpty_y1axqb_k$();
        } else {
          tmp_2 = false;
        }
        if (tmp_2) {
          tmp$ret$3 = true;
          break $l$block_2;
        }
        var tmp0_iterator_0 = this_1.iterator_jk1svi_k$();
        while (tmp0_iterator_0.hasNext_bitz1p_k$()) {
          var element_0 = tmp0_iterator_0.next_20eer_k$();
          // Inline function 'com.davidsnake.game.journey.Channel.<get-on>.<anonymous>' call
          if (!element_0.get_on_kntnrs_k$()) {
            tmp$ret$3 = false;
            break $l$block_2;
          }
        }
        tmp$ret$3 = true;
      }
      tmp = tmp$ret$3;
    }
    return tmp;
  };
  protoOf(Channel).get_lit_18j1ea_k$ = function () {
    var tmp$ret$0;
    $l$block: {
      // Inline function 'kotlin.collections.count' call
      var this_0 = this.sources_1;
      var tmp;
      if (isInterface(this_0, Collection)) {
        tmp = this_0.isEmpty_y1axqb_k$();
      } else {
        tmp = false;
      }
      if (tmp) {
        tmp$ret$0 = 0;
        break $l$block;
      }
      var count = 0;
      var tmp0_iterator = this_0.iterator_jk1svi_k$();
      while (tmp0_iterator.hasNext_bitz1p_k$()) {
        var element = tmp0_iterator.next_20eer_k$();
        // Inline function 'com.davidsnake.game.journey.Channel.<get-lit>.<anonymous>' call
        if (element.get_on_kntnrs_k$()) {
          count = count + 1 | 0;
          checkCountOverflow(count);
        }
      }
      tmp$ret$0 = count;
    }
    return tmp$ret$0;
  };
  function Gem(color, of) {
    this.color_1 = color;
    this.of_1 = of;
  }
  protoOf(Gem).get_on_kntnrs_k$ = function () {
    var tmp$ret$0;
    $l$block_0: {
      // Inline function 'kotlin.collections.any' call
      var this_0 = this.of_1;
      var tmp;
      if (isInterface(this_0, Collection)) {
        tmp = this_0.isEmpty_y1axqb_k$();
      } else {
        tmp = false;
      }
      if (tmp) {
        tmp$ret$0 = false;
        break $l$block_0;
      }
      var tmp0_iterator = this_0.iterator_jk1svi_k$();
      while (tmp0_iterator.hasNext_bitz1p_k$()) {
        var element = tmp0_iterator.next_20eer_k$();
        // Inline function 'com.davidsnake.game.journey.Gem.<get-on>.<anonymous>' call
        if (element.get_on_kntnrs_k$()) {
          tmp$ret$0 = true;
          break $l$block_0;
        }
      }
      tmp$ret$0 = false;
    }
    return tmp$ret$0;
  };
  function Source() {
  }
  function Placed() {
  }
  function Timed() {
  }
  function Button(x, y, ch, hold, x1, y1) {
    x1 = x1 === VOID ? x : x1;
    y1 = y1 === VOID ? y : y1;
    this.x_1 = x;
    this.y_1 = y;
    this.ch_1 = ch;
    this.hold_1 = hold;
    this.x1__1 = x1;
    this.y1__1 = y1;
    this.on_1 = false;
    this.onAt_1 = -1;
    this.done_1 = false;
  }
  protoOf(Button).get_x_1mhr67_k$ = function () {
    return this.x_1;
  };
  protoOf(Button).get_y_1mhr68_k$ = function () {
    return this.y_1;
  };
  protoOf(Button).get_ch_knto2a_k$ = function () {
    return this.ch_1;
  };
  protoOf(Button).get_hold_wonf2g_k$ = function () {
    return this.hold_1;
  };
  protoOf(Button).get_x1_kntnlq_k$ = function () {
    return this.x1__1;
  };
  protoOf(Button).get_y1_kntnkv_k$ = function () {
    return this.y1__1;
  };
  protoOf(Button).set_on_c8rrsp_k$ = function (_set____db54di) {
    this.on_1 = _set____db54di;
  };
  protoOf(Button).get_on_kntnrs_k$ = function () {
    return this.on_1;
  };
  protoOf(Button).set_onAt_cc49zb_k$ = function (_set____db54di) {
    this.onAt_1 = _set____db54di;
  };
  protoOf(Button).get_onAt_woru7v_k$ = function () {
    return this.onAt_1;
  };
  protoOf(Button).set_done_oww6fe_k$ = function (_set____db54di) {
    this.done_1 = _set____db54di;
  };
  protoOf(Button).get_done_wokv63_k$ = function () {
    return this.done_1;
  };
  function Plate(x, y, ch, x1, y1) {
    x1 = x1 === VOID ? x : x1;
    y1 = y1 === VOID ? y : y1;
    this.x_1 = x;
    this.y_1 = y;
    this.ch_1 = ch;
    this.x1__1 = x1;
    this.y1__1 = y1;
    this.on_1 = false;
    this.onAt_1 = -1;
  }
  protoOf(Plate).get_x_1mhr67_k$ = function () {
    return this.x_1;
  };
  protoOf(Plate).get_y_1mhr68_k$ = function () {
    return this.y_1;
  };
  protoOf(Plate).get_x1_kntnlq_k$ = function () {
    return this.x1__1;
  };
  protoOf(Plate).get_y1_kntnkv_k$ = function () {
    return this.y1__1;
  };
  protoOf(Plate).get_on_kntnrs_k$ = function () {
    return this.on_1;
  };
  protoOf(Plate).get_onAt_woru7v_k$ = function () {
    return this.onAt_1;
  };
  function Target(x, y, ch, rope, upright, hold, x1, y1) {
    x1 = x1 === VOID ? x : x1;
    y1 = y1 === VOID ? y : y1;
    this.x_1 = x;
    this.y_1 = y;
    this.ch_1 = ch;
    this.rope_1 = rope;
    this.upright_1 = upright;
    this.hold_1 = hold;
    this.x1__1 = x1;
    this.y1__1 = y1;
    this.on_1 = false;
    this.onAt_1 = -1;
    this.done_1 = false;
  }
  protoOf(Target).get_x_1mhr67_k$ = function () {
    return this.x_1;
  };
  protoOf(Target).get_y_1mhr68_k$ = function () {
    return this.y_1;
  };
  protoOf(Target).get_ch_knto2a_k$ = function () {
    return this.ch_1;
  };
  protoOf(Target).get_hold_wonf2g_k$ = function () {
    return this.hold_1;
  };
  protoOf(Target).get_x1_kntnlq_k$ = function () {
    return this.x1__1;
  };
  protoOf(Target).get_y1_kntnkv_k$ = function () {
    return this.y1__1;
  };
  protoOf(Target).get_rings_ixzd3u_k$ = function () {
    return !this.on_1 ? true : this.hold_1 > 0 ? !this.done_1 : false;
  };
  protoOf(Target).set_on_c8rrsp_k$ = function (_set____db54di) {
    this.on_1 = _set____db54di;
  };
  protoOf(Target).get_on_kntnrs_k$ = function () {
    return this.on_1;
  };
  protoOf(Target).set_onAt_cc49zb_k$ = function (_set____db54di) {
    this.onAt_1 = _set____db54di;
  };
  protoOf(Target).get_onAt_woru7v_k$ = function () {
    return this.onAt_1;
  };
  protoOf(Target).set_done_oww6fe_k$ = function (_set____db54di) {
    this.done_1 = _set____db54di;
  };
  protoOf(Target).get_done_wokv63_k$ = function () {
    return this.done_1;
  };
  function Star(x, y, ch, index) {
    this.x_1 = x;
    this.y_1 = y;
    this.ch_1 = ch;
    this.index_1 = index;
    this.on_1 = false;
    this.onAt_1 = -1;
  }
  protoOf(Star).get_on_kntnrs_k$ = function () {
    return this.on_1;
  };
  protoOf(Star).get_onAt_woru7v_k$ = function () {
    return this.onAt_1;
  };
  function Gate(x0, y0, x1, y1, ch, need, vertical, not, wall, bare) {
    not = not === VOID ? false : not;
    wall = wall === VOID ? false : wall;
    bare = bare === VOID ? false : bare;
    this.x0__1 = x0;
    this.y0__1 = y0;
    this.x1__1 = x1;
    this.y1__1 = y1;
    this.ch_1 = ch;
    this.need_1 = need;
    this.vertical_1 = vertical;
    this.not_1 = not;
    this.wall_1 = wall;
    this.bare_1 = bare;
    this.open_1 = this.not_1 ? 1.0 : 0.0;
    this.latched_1 = false;
    this.target_1 = this.not_1;
    this.keptAt_1 = -1;
    this.filled_1 = 0;
    this.filledAt_1 = -1;
  }
  protoOf(Gate).get_passable_bortxo_k$ = function () {
    return this.target_1 ? this.open_1 > 0.35 : false;
  };
  function Bridge(x0, y0, x1, y1, dir, ch, bare) {
    bare = bare === VOID ? false : bare;
    this.x0__1 = x0;
    this.y0__1 = y0;
    this.x1__1 = x1;
    this.y1__1 = y1;
    this.dir_1 = dir;
    this.ch_1 = ch;
    this.bare_1 = bare;
    this.len_1 = !(dx(this.dir_1) === 0) ? (this.x1__1 - this.x0__1 | 0) + 1 | 0 : (this.y1__1 - this.y0__1 | 0) + 1 | 0;
    this.out_1 = 0.0;
    this.latched_1 = false;
    this.keptAt_1 = -1;
  }
  protoOf(Bridge).row_adq2zq_k$ = function (x, y) {
    var tmp0_subject = this.dir_1;
    return tmp0_subject === get_RIGHT() ? x - this.x0__1 | 0 : tmp0_subject === get_LEFT() ? this.x1__1 - x | 0 : tmp0_subject === get_DOWN() ? y - this.y0__1 | 0 : this.y1__1 - y | 0;
  };
  protoOf(Bridge).passable_upfezv_k$ = function (x, y) {
    return this.out_1 >= this.row_adq2zq_k$(x, y) + 0.7;
  };
  function Companion_23() {
    this.PATIENCE_1 = 900;
    this.BLEAT_1 = 200;
    this.TROT_1 = 108;
  }
  var Companion_instance_23;
  function Companion_getInstance_23() {
    return Companion_instance_23;
  }
  function Sheep(homeX, homeY, patience) {
    patience = patience === VOID ? 900 : patience;
    this.homeX_1 = homeX;
    this.homeY_1 = homeY;
    this.patience_1 = patience;
    this.x_1 = this.homeX_1;
    this.y_1 = this.homeY_1;
    this.px_1 = this.homeX_1;
    this.py_1 = this.homeY_1;
    this.hop_1 = 0;
    this.face_1 = get_DOWN();
    this.alone_1 = 0;
    this.bleatAt_1 = -9999;
    this.noAt_1 = -9999;
  }
  protoOf(Sheep).get_restless_xnp2ye_k$ = function () {
    return this.alone_1 > (this.patience_1 - 200 | 0);
  };
  function Harp(x, y, loose) {
    loose = loose === VOID ? false : loose;
    this.x_1 = x;
    this.y_1 = y;
    this.loose_1 = loose;
    this.taken_1 = false;
    this.takenAt_1 = 0;
  }
  function HarpRoom(x0, y0, x1, y1) {
    this.x0__1 = x0;
    this.y0__1 = y0;
    this.x1__1 = x1;
    this.y1__1 = y1;
  }
  function Lamp(x, y, dir, order) {
    this.x_1 = x;
    this.y_1 = y;
    this.dir_1 = dir;
    this.order_1 = order;
    this.lit_1 = false;
    this.litAt_1 = -1;
  }
  function within($this, x, y) {
    return $this.has_b7tqee_k$(x, y) ? (imul(x - $this.px_1 | 0, dx($this.dir_1)) + imul(y - $this.py_1 | 0, dy($this.dir_1)) | 0) >= 0 : false;
  }
  function behind($this, x, y) {
    return (imul(x - $this.px_1 | 0, dx($this.dir_1)) + imul(y - $this.py_1 | 0, dy($this.dir_1)) | 0) < 0;
  }
  function Room(name, x0, y0, x1, y1, px, py, dir, ex, ey, order) {
    this.name_1 = name;
    this.x0__1 = x0;
    this.y0__1 = y0;
    this.x1__1 = x1;
    this.y1__1 = y1;
    this.px_1 = px;
    this.py_1 = py;
    this.dir_1 = dir;
    this.ex_1 = ex;
    this.ey_1 = ey;
    this.order_1 = order;
    this.seen_1 = false;
  }
  protoOf(Room).has_b7tqee_k$ = function (x, y) {
    var tmp;
    var containsLower = this.x0__1;
    if (x <= this.x1__1 ? containsLower <= x : false) {
      var containsLower_0 = this.y0__1;
      tmp = y <= this.y1__1 ? containsLower_0 <= y : false;
    } else {
      tmp = false;
    }
    return tmp;
  };
  protoOf(Room).copies_f0jq79_k$ = function (x, y, d) {
    return within(this, x, y) ? within(this, x - dx(d) | 0, y - dy(d) | 0) : false;
  };
  protoOf(Room).leaves_v7wzlo_k$ = function (x, y, d) {
    return (behind(this, x, y) ? within(this, x - dx(d) | 0, y - dy(d) | 0) : false) ? (abs(x - this.px_1 | 0) + abs(y - this.py_1 | 0) | 0) < (abs(x - this.ex_1 | 0) + abs(y - this.ey_1 | 0) | 0) : false;
  };
  protoOf(Room).enters_gbvomb_k$ = function (x, y, d) {
    return within(this, x, y) ? !within(this, x - dx(d) | 0, y - dy(d) | 0) : false;
  };
  function View(left, top, areas) {
    this.left_1 = left;
    this.top_1 = top;
    this.areas_1 = areas;
  }
  protoOf(View).has_b7tqee_k$ = function (x, y) {
    var tmp$ret$0;
    $l$block_0: {
      // Inline function 'kotlin.collections.any' call
      var this_0 = this.areas_1;
      var tmp;
      if (isInterface(this_0, Collection)) {
        tmp = this_0.isEmpty_y1axqb_k$();
      } else {
        tmp = false;
      }
      if (tmp) {
        tmp$ret$0 = false;
        break $l$block_0;
      }
      var tmp0_iterator = this_0.iterator_jk1svi_k$();
      while (tmp0_iterator.hasNext_bitz1p_k$()) {
        var element = tmp0_iterator.next_20eer_k$();
        // Inline function 'com.davidsnake.game.journey.View.has.<anonymous>' call
        var tmp_0;
        var containsLower = element[0];
        if (x <= element[2] ? containsLower <= x : false) {
          var containsLower_0 = element[1];
          tmp_0 = y <= element[3] ? containsLower_0 <= y : false;
        } else {
          tmp_0 = false;
        }
        if (tmp_0) {
          tmp$ret$0 = true;
          break $l$block_0;
        }
      }
      tmp$ret$0 = false;
    }
    return tmp$ret$0;
  };
  function Sling(x, y) {
    this.x_1 = x;
    this.y_1 = y;
    this.usedAt_1 = -9999;
    this.empty_1 = 0;
  }
  function Stone(x, y, d) {
    this.x_1 = x;
    this.y_1 = y;
    this.d_1 = d;
    this.k_1 = 0;
    this.done_1 = false;
  }
  function Twin(homeX, homeY, homeDir, mirror, skin, shield) {
    skin = skin === VOID ? 'jonathan' : skin;
    shield = shield === VOID ? -1 : shield;
    this.homeX_1 = homeX;
    this.homeY_1 = homeY;
    this.homeDir_1 = homeDir;
    this.mirror_1 = mirror;
    this.skin_1 = skin;
    this.shield_1 = shield;
    this.x_1 = this.homeX_1;
    this.y_1 = this.homeY_1;
    this.dir_1 = this.homeDir_1;
    this.gone_1 = false;
    this.seenX_1 = this.homeX_1;
    this.seenY_1 = this.homeY_1;
    this.wasX_1 = this.seenX_1;
    this.wasY_1 = this.seenY_1;
    this.step_1 = 0.0;
    this.toX_1 = this.seenX_1;
    this.toY_1 = this.seenY_1;
    this.offX_1 = 0.0;
    this.offY_1 = 0.0;
    this.clangAt_1 = -9999;
    this.room_1 = null;
  }
  protoOf(Twin).glide_u5xj36_k$ = function (d, k, open) {
    var tmp;
    if (open) {
      tmp = k;
    } else {
      // Inline function 'kotlin.math.sin' call
      var x = k * get_PI();
      tmp = 0.24 * Math.sin(x);
    }
    var far = tmp;
    var nx = this.x_1 + dx(d) * far;
    var ny = this.y_1 + dy(d) * far;
    // Inline function 'kotlin.math.abs' call
    var x_0 = nx - this.toX_1;
    var tmp_0 = Math.abs(x_0);
    // Inline function 'kotlin.math.abs' call
    var x_1 = ny - this.toY_1;
    if (tmp_0 + Math.abs(x_1) > 0.1) {
      this.offX_1 = this.offX_1 + (this.toX_1 - nx);
      this.offY_1 = this.offY_1 + (this.toY_1 - ny);
    }
    this.toX_1 = nx;
    this.toY_1 = ny;
    this.offX_1 = this.offX_1 * 0.89;
    this.offY_1 = this.offY_1 * 0.89;
    this.wasX_1 = this.seenX_1;
    this.wasY_1 = this.seenY_1;
    this.seenX_1 = nx + this.offX_1;
    this.seenY_1 = ny + this.offY_1;
    this.step_1 = open ? k : 0.0;
  };
  protoOf(Twin).stand_7y88p2_k$ = function () {
    this.toX_1 = this.x_1;
    this.toY_1 = this.y_1;
    this.offX_1 = 0.0;
    this.offY_1 = 0.0;
    this.seenX_1 = this.toX_1;
    this.seenY_1 = this.toY_1;
    this.wasX_1 = this.toX_1;
    this.wasY_1 = this.toY_1;
    this.step_1 = 0.0;
  };
  protoOf(Twin).get_glass_irza6r_k$ = function () {
    return this.mirror_1 ? this.skin_1 === 'jonathan' : false;
  };
  protoOf(Twin).startX_g3ws66_k$ = function (ox) {
    var tmp0_safe_receiver = this.room_1;
    var tmp;
    if (tmp0_safe_receiver == null) {
      tmp = null;
    } else {
      // Inline function 'kotlin.takeIf' call
      // Inline function 'kotlin.contracts.contract' call
      var tmp_0;
      // Inline function 'com.davidsnake.game.journey.Twin.startX.<anonymous>' call
      if (this.get_glass_irza6r_k$() ? !(dy(tmp0_safe_receiver.dir_1) === 0) : false) {
        tmp_0 = tmp0_safe_receiver;
      } else {
        tmp_0 = null;
      }
      tmp = tmp_0;
    }
    var tmp1_safe_receiver = tmp;
    var tmp_1;
    if (tmp1_safe_receiver == null) {
      tmp_1 = null;
    } else {
      // Inline function 'kotlin.let' call
      // Inline function 'kotlin.contracts.contract' call
      // Inline function 'com.davidsnake.game.journey.Twin.startX.<anonymous>' call
      tmp_1 = ox - tmp1_safe_receiver.px_1 | 0;
    }
    var tmp2_elvis_lhs = tmp_1;
    return this.homeX_1 - (tmp2_elvis_lhs == null ? 0 : tmp2_elvis_lhs) | 0;
  };
  protoOf(Twin).startY_frsvr3_k$ = function (oy) {
    var tmp0_safe_receiver = this.room_1;
    var tmp;
    if (tmp0_safe_receiver == null) {
      tmp = null;
    } else {
      // Inline function 'kotlin.takeIf' call
      // Inline function 'kotlin.contracts.contract' call
      var tmp_0;
      // Inline function 'com.davidsnake.game.journey.Twin.startY.<anonymous>' call
      if (this.get_glass_irza6r_k$() ? !(dx(tmp0_safe_receiver.dir_1) === 0) : false) {
        tmp_0 = tmp0_safe_receiver;
      } else {
        tmp_0 = null;
      }
      tmp = tmp_0;
    }
    var tmp1_safe_receiver = tmp;
    var tmp_1;
    if (tmp1_safe_receiver == null) {
      tmp_1 = null;
    } else {
      // Inline function 'kotlin.let' call
      // Inline function 'kotlin.contracts.contract' call
      // Inline function 'com.davidsnake.game.journey.Twin.startY.<anonymous>' call
      tmp_1 = oy - tmp1_safe_receiver.py_1 | 0;
    }
    var tmp2_elvis_lhs = tmp_1;
    return this.homeY_1 + (tmp2_elvis_lhs == null ? 0 : tmp2_elvis_lhs) | 0;
  };
  protoOf(Twin).covers_x18rwc_k$ = function (cx, cy, d) {
    var tmp;
    if (this.shield_1 >= 0 ? !this.gone_1 : false) {
      var tmp_0;
      if (!(dx(d) === 0)) {
        var tmp_1;
        if (cx === this.x_1) {
          var containsLower = this.y_1 - this.shield_1 | 0;
          tmp_1 = cy <= (this.y_1 + this.shield_1 | 0) ? containsLower <= cy : false;
        } else {
          tmp_1 = false;
        }
        tmp_0 = tmp_1;
      } else {
        var tmp_2;
        if (cy === this.y_1) {
          var containsLower_0 = this.x_1 - this.shield_1 | 0;
          tmp_2 = cx <= (this.x_1 + this.shield_1 | 0) ? containsLower_0 <= cx : false;
        } else {
          tmp_2 = false;
        }
        tmp_0 = tmp_2;
      }
      tmp = tmp_0;
    } else {
      tmp = false;
    }
    return tmp;
  };
  protoOf(Twin).way_5b8h3d_k$ = function (d) {
    return (this.mirror_1 ? !(dx(d) === 0) : false) ? (d + 2 | 0) % 4 | 0 : d;
  };
  function Sun(x, y, hold, x1, y1) {
    x1 = x1 === VOID ? x : x1;
    y1 = y1 === VOID ? y : y1;
    this.x_1 = x;
    this.y_1 = y;
    this.hold_1 = hold;
    this.x1__1 = x1;
    this.y1__1 = y1;
    this.onAt_1 = -9999;
  }
  protoOf(Sun).get_x_1mhr67_k$ = function () {
    return this.x_1;
  };
  protoOf(Sun).get_y_1mhr68_k$ = function () {
    return this.y_1;
  };
  protoOf(Sun).get_x1_kntnlq_k$ = function () {
    return this.x1__1;
  };
  protoOf(Sun).get_y1_kntnkv_k$ = function () {
    return this.y1__1;
  };
  function Laps(x0, y0, x1, y1, ch, need, line, above) {
    line = line === VOID ? -1 : line;
    above = above === VOID ? true : above;
    this.x0__1 = x0;
    this.y0__1 = y0;
    this.x1__1 = x1;
    this.y1__1 = y1;
    this.ch_1 = ch;
    this.need_1 = need;
    this.line_1 = line;
    this.above_1 = above;
    this.on_1 = false;
    this.onAt_1 = -1;
    this.turns_1 = 0.0;
    this.done_1 = 0;
    this.last_1 = 0;
  }
  protoOf(Laps).get_on_kntnrs_k$ = function () {
    return this.on_1;
  };
  protoOf(Laps).get_onAt_woru7v_k$ = function () {
    return this.onAt_1;
  };
  protoOf(Laps).crosses_mxhbla_k$ = function (ax, ay, bx, by) {
    var tmp;
    var tmp_0;
    var tmp_1;
    var tmp_2;
    if (this.line_1 < 0 ? true : !(ay === by)) {
      tmp_2 = true;
    } else {
      // Inline function 'kotlin.comparisons.maxOf' call
      tmp_2 = !(Math.max(ax, bx) === this.line_1);
    }
    if (tmp_2) {
      tmp_1 = true;
    } else {
      // Inline function 'kotlin.comparisons.minOf' call
      tmp_1 = !(Math.min(ax, bx) === (this.line_1 - 1 | 0));
    }
    if (tmp_1) {
      tmp_0 = true;
    } else {
      tmp_0 = this.above_1 ? by >= this.y0__1 : by <= this.y1__1;
    }
    if (tmp_0) {
      tmp = 0;
    } else {
      if (bx > ax === this.above_1) {
        tmp = 1;
      } else {
        tmp = -1;
      }
    }
    return tmp;
  };
  protoOf(Laps).before_xu1xhd_k$ = function (cx, cy) {
    // Inline function 'kotlin.math.atan2' call
    var y = this.above_1 ? (this.y0__1 - 1 | 0) - this.get_y_1mhr68_k$() : (this.y1__1 + 1 | 0) - this.get_y_1mhr68_k$();
    var x = this.line_1 - 0.5 - this.get_x_1mhr67_k$();
    var at = Math.atan2(y, x);
    // Inline function 'kotlin.math.atan2' call
    var y_0 = cy - this.get_y_1mhr68_k$();
    var x_0 = cx - this.get_x_1mhr67_k$();
    var a = Math.atan2(y_0, x_0) - at;
    if (a > get_PI())
      a = a - 2 * get_PI();
    if (a < -get_PI())
      a = a + 2 * get_PI();
    return a < 0.0 ? -1 : 1;
  };
  protoOf(Laps).get_x_1mhr67_k$ = function () {
    return (this.x0__1 + this.x1__1 | 0) / 2.0;
  };
  protoOf(Laps).get_y_1mhr68_k$ = function () {
    return (this.y0__1 + this.y1__1 | 0) / 2.0;
  };
  function Portal(x, y, color) {
    this.x_1 = x;
    this.y_1 = y;
    this.color_1 = color;
  }
  protoOf(Portal).get_other_iwivon_k$ = function () {
    var tmp = this.other_1;
    if (!(tmp == null))
      return tmp;
    else {
      throwUninitializedPropertyAccessException('other');
    }
  };
  function SeaPath(ch, holdTicks, closeTicks) {
    this.ch_1 = ch;
    this.holdTicks_1 = holdTicks;
    this.closeTicks_1 = closeTicks;
    this.hold_1 = this.holdTicks_1;
    this.cells_1 = ArrayList_init_$Create$();
    this.k_1 = HashMap_init_$Create$();
    this.len_1 = 0;
    this.t_1 = -1;
  }
  protoOf(SeaPath).closedTo_i2n4lj_k$ = function () {
    return this.t_1 < 0 ? 1.0E9 : (this.t_1 - this.hold_1 | 0) / this.closeTicks_1;
  };
  protoOf(SeaPath).openTo_gpo8ez_k$ = function () {
    return this.t_1 < 0 ? -1.0 : this.t_1 / 12.0;
  };
  protoOf(SeaPath).again_1j7vq8_k$ = function () {
    var whole = imul(this.len_1, 12);
    if (this.t_1 <= whole)
      return false;
    this.t_1 = whole;
    return true;
  };
  protoOf(SeaPath).left_1z407_k$ = function () {
    var tmp;
    if (this.t_1 < 0) {
      tmp = 0.0;
    } else {
      // Inline function 'kotlin.math.max' call
      var b = 1 - this.t_1 / this.hold_1;
      tmp = Math.max(0.0, b);
    }
    return tmp;
  };
  protoOf(SeaPath).dry_7vgxn1_k$ = function (cell) {
    var tmp0_elvis_lhs = this.k_1.get_wei43m_k$(cell);
    var tmp;
    if (tmp0_elvis_lhs == null) {
      return false;
    } else {
      tmp = tmp0_elvis_lhs;
    }
    var i = tmp;
    return (this.t_1 >= 0 ? i <= this.openTo_gpo8ez_k$() : false) ? i >= this.closedTo_i2n4lj_k$() : false;
  };
  function Lane(sx, sy, d, len, splash, target, targetAt) {
    this.sx_1 = sx;
    this.sy_1 = sy;
    this.d_1 = d;
    this.len_1 = len;
    this.splash_1 = splash;
    this.target_1 = target;
    this.targetAt_1 = targetAt;
  }
  function Saul(lane, born, aim, tower) {
    this.lane_1 = lane;
    this.born_1 = born;
    this.aim_1 = aim;
    this.tower_1 = tower;
    this.gone_1 = false;
    this.thrown_1 = false;
    this.hitAt_1 = -1;
  }
  function Spear(lane, born) {
    this.lane_1 = lane;
    this.born_1 = born;
    this.done_1 = false;
    this.struck_1 = false;
  }
  function StuckSpear(x, y, d, at) {
    this.x_1 = x;
    this.y_1 = y;
    this.d_1 = d;
    this.at_1 = at;
  }
  function Companion_24() {
    this.DOWN_1 = 540;
    this.REEL_1 = 150;
  }
  var Companion_instance_24;
  function Companion_getInstance_24() {
    return Companion_instance_24;
  }
  function Tower(x0, y0, x1, y1, dir, ax0, ay0, ax1, ay1, ch, skin, hits, calm) {
    ch = ch === VOID ? null : ch;
    skin = skin === VOID ? '' : skin;
    hits = hits === VOID ? 1 : hits;
    calm = calm === VOID ? false : calm;
    this.x0__1 = x0;
    this.y0__1 = y0;
    this.x1__1 = x1;
    this.y1__1 = y1;
    this.dir_1 = dir;
    this.ax0__1 = ax0;
    this.ay0__1 = ay0;
    this.ax1__1 = ax1;
    this.ay1__1 = ay1;
    this.ch_1 = ch;
    this.skin_1 = skin;
    this.hits_1 = hits;
    this.calm_1 = calm;
    this.on_1 = false;
    this.onAt_1 = -1;
    this.hit_1 = 0;
    this.hitAt_1 = -9999;
    this.saul_1 = null;
    this.wait_1 = 0;
    this.unseen_1 = 0;
    this.downUntil_1 = -1;
    this.along_1 = !(dx(this.dir_1) === 0) ? this.y1__1 - this.y0__1 | 0 : this.x1__1 - this.x0__1 | 0;
    this.pos_1 = this.along_1 / 2.0;
  }
  protoOf(Tower).get_on_kntnrs_k$ = function () {
    return this.on_1;
  };
  protoOf(Tower).get_onAt_woru7v_k$ = function () {
    return this.onAt_1;
  };
  protoOf(Tower).get_reels_ixwmls_k$ = function () {
    return !this.on_1 ? this.hit_1 > 0 : false;
  };
  protoOf(Tower).get_px_kntnqn_k$ = function () {
    return !(dx(this.dir_1) === 0) ? this.x0__1 : this.x0__1 + this.pos_1;
  };
  protoOf(Tower).get_py_kntnqm_k$ = function () {
    return !(dx(this.dir_1) === 0) ? this.y0__1 + this.pos_1 : this.y0__1;
  };
  function Attack(x0, y0, x1, y1, rate, along) {
    this.x0__1 = x0;
    this.y0__1 = y0;
    this.x1__1 = x1;
    this.y1__1 = y1;
    this.rate_1 = rate;
    this.along_1 = along;
  }
  protoOf(Attack).has_b7tqee_k$ = function (x, y) {
    var tmp;
    var containsLower = this.x0__1;
    if (x <= this.x1__1 ? containsLower <= x : false) {
      var containsLower_0 = this.y0__1;
      tmp = y <= this.y1__1 ? containsLower_0 <= y : false;
    } else {
      tmp = false;
    }
    return tmp;
  };
  function Region(x0, y0, x1, y1, what) {
    what = what === VOID ? '' : what;
    this.x0__1 = x0;
    this.y0__1 = y0;
    this.x1__1 = x1;
    this.y1__1 = y1;
    this.what_1 = what;
  }
  protoOf(Region).has_mybgva_k$ = function (x, y) {
    return ((x >= this.x0__1 - 0.5 ? x <= this.x1__1 + 0.5 : false) ? y >= this.y0__1 - 0.5 : false) ? y <= this.y1__1 + 0.5 : false;
  };
  function Show$gfx$lambda(this$0) {
    return function (i) {
      return this$0.game_1.map_1.sliceName_xeut1h_k$(i);
    };
  }
  function Show(canvas, atlas, places, zones, picture, log, nth) {
    this.canvas_1 = canvas;
    this.zones_1 = zones;
    this.log_1 = log;
    this.nth_1 = nth;
    this.replay_1 = new Replay(toList(this.zones_1), split(this.log_1, charArrayOf([_Char___init__impl__6a9atx(10)])), this.nth_1);
    this.game_1 = this.replay_1.game_1;
    this.scene_1 = new Scene(this.game_1);
    var tmp = this;
    // Inline function 'kotlin.also' call
    var this_0 = new CanvasGfx(this.canvas_1.getContext('2d'), atlas, places, picture);
    // Inline function 'kotlin.contracts.contract' call
    // Inline function 'com.davidsnake.game.web.Show.gfx.<anonymous>' call
    var tmp_0 = this_0;
    tmp_0.sliceName_1 = Show$gfx$lambda(this);
    tmp.gfx_1 = this_0;
    this.end = this.replay_1.end_1;
    this.strange = this.replay_1.strange_1;
  }
  protoOf(Show).get_end_18j6ha_k$ = function () {
    return this.end;
  };
  protoOf(Show).get_strange_tuxsh9_k$ = function () {
    return this.strange;
  };
  protoOf(Show).to = function (tick) {
    while (this.game_1.ticks_1 < tick) {
      this.replay_1.tick_pmio1f_k$();
      var tmp0_iterator = this.game_1.events_1.iterator_jk1svi_k$();
      while (tmp0_iterator.hasNext_bitz1p_k$()) {
        var e = tmp0_iterator.next_20eer_k$();
        this.scene_1.happened_hoadm6_k$(e);
      }
      this.game_1.events_1.clear_j9egeb_k$();
      this.scene_1.step_kg6zje_k$(5 / 1000.0);
    }
  };
  protoOf(Show).ready = function () {
    var a = this.game_1.camera_1.left_7c74x_k$(1.0);
    // Inline function 'kotlin.math.floor' call
    var tmp = a + 0.5;
    Companion_getInstance_21();
    var x = tmp / 20;
    var tmp$ret$0 = Math.floor(x);
    var i0 = coerceAtLeast(numberToInt(tmp$ret$0), 0);
    // Inline function 'kotlin.math.floor' call
    var tmp_0 = a + 0.5 + this.game_1.viewW_1;
    Companion_getInstance_21();
    var x_0 = tmp_0 / 20;
    var tmp$ret$1 = Math.floor(x_0);
    var i1 = numberToInt(tmp$ret$1);
    this.gfx_1.keep_84mb63_k$(i0, i1);
    return this.gfx_1.ready_te7xct_k$(i0, i1);
  };
  protoOf(Show).draw = function () {
    var tmp = this.canvas_1.width;
    var tmp_0 = numberToDouble(isNumber(tmp) ? tmp : THROW_CCE());
    var tmp_1 = this.canvas_1.height;
    return this.scene_1.draw_hmyuoq_k$(this.gfx_1, tmp_0, numberToDouble(isNumber(tmp_1) ? tmp_1 : THROW_CCE()), 1.0);
  };
  protoOf(Show).missing = function () {
    // Inline function 'kotlin.collections.toTypedArray' call
    var this_0 = sorted(this.gfx_1.missing_1);
    return copyToArray(this_0);
  };
  protoOf(Show).times = function (kind) {
    var r = new Replay(toList(this.zones_1), split(this.log_1, charArrayOf([_Char___init__impl__6a9atx(10)])), this.nth_1);
    var at = ArrayList_init_$Create$();
    while (r.game_1.ticks_1 < r.end_1) {
      r.tick_pmio1f_k$();
      var tmp$ret$0;
      $l$block_0: {
        // Inline function 'kotlin.collections.any' call
        var this_0 = r.game_1.events_1;
        var tmp;
        if (isInterface(this_0, Collection)) {
          tmp = this_0.isEmpty_y1axqb_k$();
        } else {
          tmp = false;
        }
        if (tmp) {
          tmp$ret$0 = false;
          break $l$block_0;
        }
        var tmp0_iterator = this_0.iterator_jk1svi_k$();
        while (tmp0_iterator.hasNext_bitz1p_k$()) {
          var element = tmp0_iterator.next_20eer_k$();
          // Inline function 'com.davidsnake.game.web.Show.times.<anonymous>' call
          if (element.kind_1 === kind) {
            tmp$ret$0 = true;
            break $l$block_0;
          }
        }
        tmp$ret$0 = false;
      }
      if (tmp$ret$0) {
        var tmp_0 = r.game_1.ticks_1;
        at.add_utx5q5_k$(imul(tmp_0, 5) / 1000.0);
      }
      r.game_1.events_1.clear_j9egeb_k$();
    }
    // Inline function 'kotlin.collections.toTypedArray' call
    return copyToArray(at);
  };
  protoOf(Show).views = function () {
    // Inline function 'kotlin.collections.toTypedArray' call
    // Inline function 'kotlin.collections.mapIndexed' call
    var this_0 = this.game_1.views_1;
    // Inline function 'kotlin.collections.mapIndexedTo' call
    var destination = ArrayList_init_$Create$_0(collectionSizeOrDefault(this_0, 10));
    var index = 0;
    var tmp0_iterator = this_0.iterator_jk1svi_k$();
    while (tmp0_iterator.hasNext_bitz1p_k$()) {
      var item = tmp0_iterator.next_20eer_k$();
      // Inline function 'com.davidsnake.game.web.Show.views.<anonymous>' call
      var tmp1 = index;
      index = tmp1 + 1 | 0;
      var i = checkIndexOverflow(tmp1);
      var x = numberToInt(item.left_1 + 0.5);
      var y = numberToInt(item.top_1 + 0.5);
      var tmp$ret$1;
      $l$block: {
        // Inline function 'kotlin.collections.firstOrNull' call
        var tmp0_iterator_0 = this.game_1.rooms_1.iterator_jk1svi_k$();
        while (tmp0_iterator_0.hasNext_bitz1p_k$()) {
          var element = tmp0_iterator_0.next_20eer_k$();
          // Inline function 'com.davidsnake.game.web.Show.views.<anonymous>.<anonymous>' call
          if (element.x0__1 === x ? element.y0__1 === y : false) {
            tmp$ret$1 = element;
            break $l$block;
          }
        }
        tmp$ret$1 = null;
      }
      var tmp0_safe_receiver = tmp$ret$1;
      var tmp1_elvis_lhs = tmp0_safe_receiver == null ? null : tmp0_safe_receiver.name_1;
      var tmp$ret$2 = '' + i + ' ' + (tmp1_elvis_lhs == null ? this.game_1.map_1.zoneAt_6l0jg9_k$(x + 1 | 0).name_1 + ' ' + (x - this.game_1.map_1.zoneAt_6l0jg9_k$(x + 1 | 0).x0__1 | 0) + ',' + y : tmp1_elvis_lhs);
      destination.add_utx5q5_k$(tmp$ret$2);
    }
    return copyToArray(destination);
  };
  protoOf(Show).stand = function (i) {
    return this.game_1.camera_1.stand_3vo4c2_k$(i);
  };
  protoOf(Show).corner = function (room) {
    // Inline function 'kotlin.let' call
    var tmp$ret$1;
    $l$block: {
      // Inline function 'kotlin.collections.first' call
      var tmp0_iterator = this.game_1.rooms_1.iterator_jk1svi_k$();
      while (tmp0_iterator.hasNext_bitz1p_k$()) {
        var element = tmp0_iterator.next_20eer_k$();
        // Inline function 'com.davidsnake.game.web.Show.corner.<anonymous>' call
        if (element.name_1 === room) {
          tmp$ret$1 = element;
          break $l$block;
        }
      }
      throw NoSuchElementException_init_$Create$_0('Collection contains no element matching the predicate.');
    }
    // Inline function 'kotlin.contracts.contract' call
    // Inline function 'com.davidsnake.game.web.Show.corner.<anonymous>' call
    var it = tmp$ret$1;
    // Inline function 'kotlin.arrayOf' call
    // Inline function 'kotlin.js.unsafeCast' call
    // Inline function 'kotlin.js.asDynamic' call
    return [it.x0__1, it.y0__1];
  };
  protoOf(Show).edge = function () {
    // Inline function 'kotlin.arrayOf' call
    // Inline function 'kotlin.js.unsafeCast' call
    // Inline function 'kotlin.js.asDynamic' call
    return [this.game_1.camera_1.left_7c74x_k$(1.0), this.game_1.camera_1.top_ar4hin_k$(1.0)];
  };
  protoOf(Show).state = function () {
    return '' + this.game_1.state_1 + ' ' + this.game_1.get_ox_kntnri_k$() + ',' + this.game_1.get_oy_kntnrh_k$() + ' notes ' + this.game_1.notes_1;
  };
  function Run$run$lambda(this$0) {
    return function (it) {
      this$0.lines_1.add_utx5q5_k$(it);
      return Unit_instance;
    };
  }
  function Run$gfx$lambda(this$0) {
    return function (i) {
      return this$0.run_1.game_1.map_1.sliceName_xeut1h_k$(i);
    };
  }
  function Run$frame$lambda(this$0) {
    return function (e) {
      this$0.heard_1.addAll_h3ej1q_k$(Sounds_getInstance().of_3rb6xu_k$(e, this$0.run_1.game_1.distance_jqckuj_k$(e.x_1, e.y_1)));
      return Unit_instance;
    };
  }
  function Run$scenery$lambda(it) {
    return it + 1 | 0;
  }
  function Run$scenery$lambda_0(this$0) {
    return function (it) {
      return this$0.run_1.game_1.map_1.sliceName_xeut1h_k$(it);
    };
  }
  function Run$scenery$lambda_1(it) {
    return !(it == null);
  }
  function Run$scenery$lambda_2(it) {
    return ensureNotNull(it);
  }
  function Run$fingers$lambda(this$0) {
    return function (t, x, y) {
      this$0.run_1.down_557bvy_k$(t, x, y);
      return Unit_instance;
    };
  }
  function Run$fingers$lambda_0(this$0) {
    return function (t, x, y) {
      this$0.run_1.move_lizkjh_k$(t, x, y);
      return Unit_instance;
    };
  }
  function Run$fingers$lambda_1(this$0) {
    return function (t, how, x, y) {
      this$0.run_1.up_a7bxqs_k$(t, x, y, !(how === 'up'));
      return Unit_instance;
    };
  }
  function Run$skip$lambda(it) {
    return Unit_instance;
  }
  function Run(canvas, atlas, places, zones, picture, seed, from, how, version, wall, hebrew) {
    this.canvas_1 = canvas;
    this.lines_1 = ArrayList_init_$Create$();
    var tmp = this;
    var tmp_0 = toList(zones);
    var tmp_1 = Companion_instance_19.of_5gnbr7_k$(from);
    var tmp_2 = Companion_getInstance_22().of_5gnbr7_k$(how);
    tmp.run_1 = new JourneySession(tmp_0, seed, tmp_1, tmp_2, version, wall, Run$run$lambda(this));
    var tmp_3 = this;
    // Inline function 'kotlin.also' call
    var this_0 = new CanvasGfx(this.canvas_1.getContext('2d'), atlas, places, picture);
    // Inline function 'kotlin.contracts.contract' call
    // Inline function 'com.davidsnake.game.web.Run.gfx.<anonymous>' call
    var tmp_4 = this_0;
    tmp_4.sliceName_1 = Run$gfx$lambda(this);
    tmp_3.gfx_1 = this_0;
    this.heard_1 = ArrayList_init_$Create$();
    this.run_1.scene_1.hebrew_1 = hebrew;
    var tmp_5 = this;
    var tmp_6 = Run$fingers$lambda(this);
    var tmp_7 = Run$fingers$lambda_0(this);
    tmp_5.fingers_1 = new Fingers(tmp_6, tmp_7, Run$fingers$lambda_1(this));
  }
  protoOf(Run).frame = function (ms) {
    this.heard_1.clear_j9egeb_k$();
    this.run_1.frame_2u8o21_k$(ms, Run$frame$lambda(this));
    // Inline function 'kotlin.collections.toTypedArray' call
    // Inline function 'kotlin.collections.map' call
    var this_0 = this.heard_1;
    // Inline function 'kotlin.collections.mapTo' call
    var destination = ArrayList_init_$Create$_0(collectionSizeOrDefault(this_0, 10));
    var tmp0_iterator = this_0.iterator_jk1svi_k$();
    while (tmp0_iterator.hasNext_bitz1p_k$()) {
      var item = tmp0_iterator.next_20eer_k$();
      // Inline function 'com.davidsnake.game.web.Run.frame.<anonymous>' call
      // Inline function 'kotlin.arrayOf' call
      // Inline function 'kotlin.js.unsafeCast' call
      // Inline function 'kotlin.js.asDynamic' call
      var tmp$ret$3 = [item.name_1, item.volume_1, item.rate_1, item.delay_1];
      destination.add_utx5q5_k$(tmp$ret$3);
    }
    return copyToArray(destination);
  };
  protoOf(Run).draw = function () {
    var a = this.run_1.game_1.camera_1.left_7c74x_k$(1.0);
    // Inline function 'kotlin.math.floor' call
    var tmp = a + 0.5;
    Companion_getInstance_21();
    var x = tmp / 20;
    var tmp$ret$0 = Math.floor(x);
    var i0 = numberToInt(tmp$ret$0);
    // Inline function 'kotlin.math.floor' call
    var tmp_0 = a + 0.5 + this.run_1.game_1.viewW_1;
    Companion_getInstance_21();
    var x_0 = tmp_0 / 20;
    var tmp$ret$1 = Math.floor(x_0);
    var i1 = numberToInt(tmp$ret$1);
    // Inline function 'kotlin.comparisons.maxOf' call
    var b = i0 - 1 | 0;
    var tmp$ret$2 = Math.max(0, b);
    this.gfx_1.keep_84mb63_k$(tmp$ret$2, i1 + 1 | 0);
    var tmp_1 = this.canvas_1.width;
    var w = numberToDouble(isNumber(tmp_1) ? tmp_1 : THROW_CCE());
    var tmp_2 = this.canvas_1.height;
    var h = numberToDouble(isNumber(tmp_2) ? tmp_2 : THROW_CCE());
    var tmp_3;
    if (this.run_1.game_1.ticks_1 === 0) {
      // Inline function 'kotlin.comparisons.maxOf' call
      var tmp$ret$3 = Math.max(0, i0);
      tmp_3 = !this.gfx_1.ready_te7xct_k$(tmp$ret$3, i1);
    } else {
      tmp_3 = false;
    }
    if (tmp_3) {
      Companion_getInstance_21();
      return this.gfx_1.box_6fpasd_k$(0.0, 0.0, w, h, -5846288);
    }
    this.run_1.scene_1.draw_hmyuoq_k$(this.gfx_1, w, h, this.run_1.get_part_wos8qk_k$());
  };
  protoOf(Run).scenery = function () {
    // Inline function 'kotlin.collections.toTypedArray' call
    var tmp = generateSequence(0, Run$scenery$lambda);
    var tmp_0 = map(tmp, Run$scenery$lambda_0(this));
    var tmp_1 = takeWhile(tmp_0, Run$scenery$lambda_1);
    var this_0 = toList_1(map(tmp_1, Run$scenery$lambda_2));
    return copyToArray(this_0);
  };
  protoOf(Run).ready = function () {
    var a = this.run_1.game_1.camera_1.left_7c74x_k$(1.0);
    // Inline function 'kotlin.math.floor' call
    var tmp = a + 0.5;
    Companion_getInstance_21();
    var x = tmp / 20;
    var tmp$ret$0 = Math.floor(x);
    var tmp_0 = coerceAtLeast(numberToInt(tmp$ret$0), 0);
    // Inline function 'kotlin.math.floor' call
    var tmp_1 = a + 0.5 + this.run_1.game_1.viewW_1;
    Companion_getInstance_21();
    var x_0 = tmp_1 / 20;
    var tmp$ret$1 = Math.floor(x_0);
    return this.gfx_1.ready_te7xct_k$(tmp_0, numberToInt(tmp$ret$1));
  };
  protoOf(Run).down = function (id, t, x, y) {
    return this.fingers_1.down_gybubm_k$(id, numberToLong(t), x, y);
  };
  protoOf(Run).move = function (id, t, x, y) {
    return this.fingers_1.move_codeul_k$(id, numberToLong(t), x, y);
  };
  protoOf(Run).up = function (id, t, x, y) {
    return this.fingers_1.up_8knbux_k$(id, numberToLong(t), x, y);
  };
  protoOf(Run).cancel = function (t) {
    this.fingers_1.cancel_1sn5ty_k$(numberToLong(t));
    this.run_1.forget_ohcu03_k$();
  };
  protoOf(Run).key = function (d) {
    return this.run_1.turn_wou2r5_k$(d, 'key');
  };
  protoOf(Run).end = function (why) {
    return this.run_1.end_laoys1_k$(why);
  };
  protoOf(Run).set = function (how) {
    return this.run_1.set_6wwil8_k$(Companion_getInstance_22().of_5gnbr7_k$(how));
  };
  protoOf(Run).get_marks_iv3db1_k$ = function () {
    return this.run_1.marks_1;
  };
  protoOf(Run).get_won_18it3n_k$ = function () {
    var tmp;
    if (this.run_1.game_1.state_1.equals(State_WON_getInstance())) {
      var tmp_0 = this.run_1.game_1.now_1 - this.run_1.game_1.wonAt_1 | 0;
      tmp = imul(tmp_0, 5) / 1000.0;
    } else {
      tmp = -1.0;
    }
    return tmp;
  };
  protoOf(Run).get_over_wos10d_k$ = function () {
    var tmp;
    if (this.run_1.game_1.state_1.equals(State_OVER_getInstance())) {
      var tmp_0 = this.run_1.game_1.now_1 - this.run_1.game_1.overAt_1 | 0;
      tmp = imul(tmp_0, 5) / 1000.0;
    } else {
      tmp = -1.0;
    }
    return tmp;
  };
  protoOf(Run).kept = function () {
    return this.run_1.kept_1yh9a_k$();
  };
  protoOf(Run).get_world_j0u92h_k$ = function () {
    return this.run_1.get_world_j0u92h_k$();
  };
  protoOf(Run).chapters = function () {
    // Inline function 'kotlin.collections.toTypedArray' call
    // Inline function 'kotlin.collections.map' call
    var this_0 = this.run_1.chapters_1;
    // Inline function 'kotlin.collections.mapTo' call
    var destination = ArrayList_init_$Create$_0(collectionSizeOrDefault(this_0, 10));
    var tmp0_iterator = this_0.iterator_jk1svi_k$();
    while (tmp0_iterator.hasNext_bitz1p_k$()) {
      var item = tmp0_iterator.next_20eer_k$();
      // Inline function 'com.davidsnake.game.web.Run.chapters.<anonymous>' call
      var at = item.component1_7eebsc_k$();
      var z = item.component2_7eebsb_k$();
      var rooms = item.component3_7eebsa_k$();
      // Inline function 'kotlin.arrayOf' call
      // Inline function 'kotlin.collections.toTypedArray' call
      var tmp$ret$0 = copyToArray(rooms);
      // Inline function 'kotlin.js.unsafeCast' call
      // Inline function 'kotlin.js.asDynamic' call
      var tmp$ret$4 = [at, z.titleEn_1, z.titleHe_1, tmp$ret$0];
      destination.add_utx5q5_k$(tmp$ret$4);
    }
    return copyToArray(destination);
  };
  protoOf(Run).log = function () {
    return joinToString_0(this.lines_1, '\n');
  };
  protoOf(Run).peek = function () {
    // Inline function 'kotlin.arrayOf' call
    // Inline function 'kotlin.js.unsafeCast' call
    // Inline function 'kotlin.js.asDynamic' call
    return [this.run_1.game_1.headX_1, this.run_1.game_1.headY_1, this.run_1.game_1.notes_1, this.run_1.game_1.now_1, this.run_1.game_1.camera_1.left_7c74x_k$(1.0), this.run_1.game_1.camera_1.top_ar4hin_k$(1.0), this.run_1.game_1.viewW_1, this.run_1.game_1.viewH_1, this.run_1.game_1.score_1, this.run_1.game_1.ticks_1];
  };
  protoOf(Run).skip = function (n) {
    // Inline function 'kotlin.repeat' call
    // Inline function 'kotlin.contracts.contract' call
    var inductionVariable = 0;
    if (inductionVariable < n)
      do {
        var index = inductionVariable;
        inductionVariable = inductionVariable + 1 | 0;
        // Inline function 'com.davidsnake.game.web.Run.skip.<anonymous>' call
        var tmp = 5;
        this.run_1.frame_2u8o21_k$(tmp, Run$skip$lambda);
      }
       while (inductionVariable < n);
  };
  function knobs() {
    // Inline function 'kotlin.collections.toTypedArray' call
    // Inline function 'kotlin.collections.map' call
    var this_0 = Companion_getInstance_22().KNOBS_1;
    // Inline function 'kotlin.collections.mapTo' call
    var destination = ArrayList_init_$Create$_0(collectionSizeOrDefault(this_0, 10));
    var tmp0_iterator = this_0.iterator_jk1svi_k$();
    while (tmp0_iterator.hasNext_bitz1p_k$()) {
      var item = tmp0_iterator.next_20eer_k$();
      // Inline function 'com.davidsnake.game.web.knobs.<anonymous>' call
      // Inline function 'kotlin.arrayOf' call
      // Inline function 'kotlin.collections.toTypedArray' call
      var this_1 = item.words_1;
      var tmp$ret$0 = copyToArray(this_1);
      // Inline function 'kotlin.js.unsafeCast' call
      // Inline function 'kotlin.js.asDynamic' call
      var tmp$ret$4 = [item.id_1, item.group_1, item.en_1, item.std_1, item.min_1, item.max_1, item.step_1, item.unit_1, tmp$ret$0];
      destination.add_utx5q5_k$(tmp$ret$4);
    }
    return copyToArray(destination);
  }
  function soundNames() {
    // Inline function 'kotlin.collections.toTypedArray' call
    var this_0 = Sounds_getInstance().NAMES_1;
    return copyToArray(this_0);
  }
  function soundRate() {
    Sounds_getInstance();
    return 22050;
  }
  function soundSamples(name) {
    return Sounds_getInstance().samples_hryaen_k$(name);
  }
  function css(c) {
    var a = (c >>> 24 | 0) / 255.0;
    return 'rgba(' + ((c >>> 16 | 0) & 255) + ',' + ((c >>> 8 | 0) & 255) + ',' + (c & 255) + ',' + a + ')';
  }
  function Place(sheet, x, y, w, h) {
    this.sheet_1 = sheet;
    this.x_1 = x;
    this.y_1 = y;
    this.w_1 = w;
    this.h_1 = h;
  }
  function load($this, i) {
    // Inline function 'kotlin.collections.contains' call
    // Inline function 'kotlin.collections.containsKey' call
    var this_0 = $this.slices_1;
    if ((isInterface(this_0, Map_0) ? this_0 : THROW_CCE()).containsKey_aw81wo_k$(i))
      return $this.slices_1.get_wei43m_k$(i);
    var tmp0_elvis_lhs = $this.get_sliceName_54u0ks_k$()(i);
    var tmp;
    if (tmp0_elvis_lhs == null) {
      return null;
    } else {
      tmp = tmp0_elvis_lhs;
    }
    var name = tmp;
    var from = $this.picture_1(name, $this.spoilt_1.remove_cedx0m_k$(name));
    var im = new Image();
    // Inline function 'kotlin.collections.set' call
    $this.slices_1.put_4fpzoq_k$(i, im);
    var again = CanvasGfx$load$lambda($this, i, im);
    var bad = CanvasGfx$load$lambda_0($this, name, again);
    var put = CanvasGfx$load$lambda_1($this, i, im);
    var tmp_0;
    if (!(!(from == null) ? typeof from === 'string' : false)) {
      tmp_0 = $this.bitmaps_1;
    } else {
      tmp_0 = false;
    }
    if (tmp_0) {
      from.then(CanvasGfx$load$lambda_2(put, bad), again);
      return im;
    }
    im.onerror = bad;
    if ($this.bitmaps_1) {
      im.onload = CanvasGfx$load$lambda_3(im, put, bad);
    }
    if (!(from == null) ? typeof from === 'string' : false)
      im.src = from;
    else {
      from.then(CanvasGfx$load$lambda_4(im), again);
    }
    return im;
  }
  function loaded($this, im) {
    return im != null ? $this.bitmaps_1 ? im.src == undefined : im.complete == true ? im.naturalWidth > 0 : false : false;
  }
  function _get_lantern__8nyfkb($this) {
    // Inline function 'kotlin.getValue' call
    var this_0 = $this.lantern$delegate_1;
    lantern$factory();
    return this_0.get_value_j01efc_k$();
  }
  function dark($this, x, y, r, strength, at) {
    if ($this.c_1.getTransform == undefined)
      return false;
    var m = $this.c_1.getTransform();
    var tmp = m.a;
    var a = numberToDouble(isNumber(tmp) ? tmp : THROW_CCE());
    var tmp_0 = m.d;
    var d = numberToDouble(isNumber(tmp_0) ? tmp_0 : THROW_CCE());
    var tmp_1 = m.e;
    var e = numberToDouble(isNumber(tmp_1) ? tmp_1 : THROW_CCE());
    var tmp_2 = m.f;
    var f = numberToDouble(isNumber(tmp_2) ? tmp_2 : THROW_CCE());
    if (((m.b != 0 ? true : m.c != 0) ? true : a * r < 8.0) ? true : d * r < 8.0)
      return false;
    var x0 = dark$sx(a, e, x - r);
    var x1 = dark$sx(a, e, x + r);
    var y0 = dark$sy(d, f, y - r);
    var y1 = dark$sy(d, f, y + r);
    var far = 4000.0;
    $this.c_1.save();
    if (!(at == null)) {
      $this.c_1.beginPath();
      var nestedLast = at.length - 1 | 0;
      var inductionVariable = 0;
      var last = getProgressionLastElement(0, nestedLast, 4);
      if (inductionVariable <= last)
        do {
          var i = inductionVariable;
          inductionVariable = inductionVariable + 4 | 0;
          $this.c_1.rect(at[i], at[i + 1 | 0], at[i + 2 | 0], at[i + 3 | 0]);
        }
         while (!(i === last));
      $this.c_1.clip();
    }
    $this.c_1.globalAlpha = strength;
    $this.c_1.drawImage(_get_lantern__8nyfkb($this), x0, y0, x1 - x0, y1 - y0);
    $this.c_1.fillStyle = 'rgb(6,6,20)';
    $this.c_1.fillRect(x0 - far, y0 - far, x1 - x0 + 2 * far, far);
    $this.c_1.fillRect(x0 - far, y1, x1 - x0 + 2 * far, far);
    $this.c_1.fillRect(x0 - far, y0, far, y1 - y0);
    $this.c_1.fillRect(x1, y0, far, y1 - y0);
    $this.c_1.restore();
    return true;
  }
  function dark$sx(a, e, v) {
    return (round(a * v + e) - e) / a;
  }
  function dark$sy(d, f, v) {
    return (round(d * v + f) - f) / d;
  }
  function CanvasGfx$load$lambda$lambda(this$0, $i, $im) {
    return function () {
      if (this$0.slices_1.get_wei43m_k$($i) === $im)
        this$0.slices_1.remove_gppy8k_k$($i);
      return Unit_instance;
    };
  }
  function CanvasGfx$load$lambda(this$0, $i, $im) {
    return function () {
      var tmp = setTimeout;
      return tmp(CanvasGfx$load$lambda$lambda(this$0, $i, $im), 1000);
    };
  }
  function CanvasGfx$load$lambda_0(this$0, $name, $again) {
    return function () {
      this$0.spoilt_1.add_utx5q5_k$($name);
      return $again();
    };
  }
  function CanvasGfx$load$lambda_1(this$0, $i, $im) {
    return function (b) {
      var tmp;
      if (this$0.slices_1.get_wei43m_k$($i) === $im) {
        var this_0 = this$0.slices_1;
        var key = $i;
        this_0.put_4fpzoq_k$(key, b);
        tmp = Unit_instance;
      } else {
        tmp = b.close();
      }
      return tmp;
    };
  }
  function CanvasGfx$load$lambda_2($put, $bad) {
    return function (b) {
      return createImageBitmap(b).then($put, $bad);
    };
  }
  function CanvasGfx$load$lambda_3($im, $put, $bad) {
    return function () {
      return createImageBitmap($im).then($put, $bad);
    };
  }
  function CanvasGfx$load$lambda_4($im) {
    return function (b) {
      $im.src = URL.createObjectURL(b);
      return null;
    };
  }
  function CanvasGfx$lantern$delegate$lambda() {
    var n = 512;
    var k = document.createElement('canvas');
    k.width = n;
    k.height = n;
    var q = k.getContext('2d');
    var g = q.createRadialGradient(n / 2 | 0, n / 2 | 0, (n / 2 | 0) * 0.55, n / 2 | 0, n / 2 | 0, n / 2 | 0);
    g.addColorStop(0.0, 'rgba(6,6,20,0)');
    g.addColorStop(0.6, 'rgba(6,6,20,0.55)');
    g.addColorStop(1.0, 'rgba(6,6,20,1)');
    q.fillStyle = g;
    q.fillRect(0, 0, n, n);
    return k;
  }
  function CanvasGfx(c, sheets, places, picture) {
    this.c_1 = c;
    this.picture_1 = picture;
    this.place_1 = HashMap_init_$Create$();
    this.slices_1 = HashMap_init_$Create$();
    var tmp0_iterator = split(places, charArrayOf([_Char___init__impl__6a9atx(10)])).iterator_jk1svi_k$();
    $l$loop: while (tmp0_iterator.hasNext_bitz1p_k$()) {
      var line = tmp0_iterator.next_20eer_k$();
      // Inline function 'kotlin.text.trim' call
      var tmp$ret$0 = toString_1(trim(isCharSequence(line) ? line : THROW_CCE()));
      var w = split(tmp$ret$0, charArrayOf([_Char___init__impl__6a9atx(32)]));
      if (w.get_size_woubt6_k$() < 5)
        continue $l$loop;
      var sheet = sheets[w.get_size_woubt6_k$() > 5 ? w.get_c1px32_k$(5) : ''];
      if (sheet != null) {
        // Inline function 'kotlin.collections.set' call
        var this_0 = this.place_1;
        var key = w.get_c1px32_k$(0);
        var value = new Place(sheet, toDouble(w.get_c1px32_k$(1)), toDouble(w.get_c1px32_k$(2)), toDouble(w.get_c1px32_k$(3)), toDouble(w.get_c1px32_k$(4)));
        this_0.put_4fpzoq_k$(key, value);
      }
    }
    this.missing_1 = HashSet_init_$Create$();
    this.spoilt_1 = HashSet_init_$Create$();
    this.bitmaps_1 = typeof createImageBitmap === 'function';
    var tmp = this;
    tmp.lantern$delegate_1 = lazy(CanvasGfx$lantern$delegate$lambda);
  }
  protoOf(CanvasGfx).get_sliceName_54u0ks_k$ = function () {
    var tmp = this.sliceName_1;
    if (!(tmp == null))
      return tmp;
    else {
      throwUninitializedPropertyAccessException('sliceName');
    }
  };
  protoOf(CanvasGfx).save_fbe7h_k$ = function () {
    this.c_1.save();
  };
  protoOf(CanvasGfx).restore_a1ykhu_k$ = function () {
    this.c_1.restore();
  };
  protoOf(CanvasGfx).move_erq98h_k$ = function (x, y) {
    this.c_1.translate(x, y);
  };
  protoOf(CanvasGfx).turn_l73chh_k$ = function (degrees) {
    this.c_1.rotate(degrees * get_PI() / 180);
  };
  protoOf(CanvasGfx).scale_ba85bu_k$ = function (x, y) {
    this.c_1.scale(x, y);
  };
  protoOf(CanvasGfx).clip_p0aq2o_k$ = function (x, y, w, h) {
    this.c_1.beginPath();
    this.c_1.rect(x, y, w, h);
    this.c_1.clip();
  };
  protoOf(CanvasGfx).alpha_laayra_k$ = function (a) {
    this.c_1.globalAlpha = a;
  };
  protoOf(CanvasGfx).sprite_gv0sud_k$ = function (name, x, y) {
    var p = this.place_1.get_wei43m_k$(name);
    if (p == null) {
      this.missing_1.add_utx5q5_k$(name);
      return Unit_instance;
    }
    this.c_1.drawImage(p.sheet_1, p.x_1, p.y_1, p.w_1, p.h_1, x - p.w_1 / 2, y - p.h_1 / 2, p.w_1, p.h_1);
  };
  protoOf(CanvasGfx).slice_odpjv2_k$ = function (i, x) {
    var im = load(this, i);
    if (!loaded(this, im))
      return false;
    this.c_1.drawImage(im, x, 0);
    return true;
  };
  protoOf(CanvasGfx).keep_84mb63_k$ = function (a, b) {
    var inductionVariable = a;
    if (inductionVariable <= b)
      do {
        var i = inductionVariable;
        inductionVariable = inductionVariable + 1 | 0;
        load(this, i);
      }
       while (!(i === b));
    var tmp1_iterator = toList_0(this.slices_1.get_keys_wop4xp_k$()).iterator_jk1svi_k$();
    while (tmp1_iterator.hasNext_bitz1p_k$()) {
      var i_0 = tmp1_iterator.next_20eer_k$();
      if (i_0 < (a - 1 | 0) ? true : i_0 > (b + 1 | 0)) {
        var old = this.slices_1.remove_gppy8k_k$(i_0);
        if (this.bitmaps_1 ? loaded(this, old) : false)
          old.close();
      }
    }
  };
  protoOf(CanvasGfx).ready_te7xct_k$ = function (a, b) {
    var tmp$ret$0;
    $l$block_0: {
      // Inline function 'kotlin.collections.all' call
      var this_0 = numberRangeToNumber(a, b);
      var tmp;
      if (isInterface(this_0, Collection)) {
        tmp = this_0.isEmpty_y1axqb_k$();
      } else {
        tmp = false;
      }
      if (tmp) {
        tmp$ret$0 = true;
        break $l$block_0;
      }
      var tmp0_iterator = this_0.iterator_jk1svi_k$();
      while (tmp0_iterator.hasNext_bitz1p_k$()) {
        var element = tmp0_iterator.next_20eer_k$();
        // Inline function 'com.davidsnake.game.web.CanvasGfx.ready.<anonymous>' call
        if (!(this.get_sliceName_54u0ks_k$()(element) == null ? true : loaded(this, this.slices_1.get_wei43m_k$(element)))) {
          tmp$ret$0 = false;
          break $l$block_0;
        }
      }
      tmp$ret$0 = true;
    }
    return tmp$ret$0;
  };
  protoOf(CanvasGfx).box_6fpasd_k$ = function (x, y, w, h, color) {
    this.c_1.fillStyle = css(color);
    this.c_1.fillRect(x, y, w, h);
  };
  protoOf(CanvasGfx).disc_bwbyhn_k$ = function (x, y, r, color) {
    this.c_1.fillStyle = css(color);
    this.c_1.beginPath();
    this.c_1.arc(x, y, r, 0, 2 * get_PI());
    this.c_1.fill();
  };
  protoOf(CanvasGfx).ring_nb459k_k$ = function (x, y, r, width, color) {
    this.c_1.strokeStyle = css(color);
    this.c_1.lineWidth = width;
    this.c_1.beginPath();
    this.c_1.arc(x, y, r, 0, 2 * get_PI());
    this.c_1.stroke();
  };
  protoOf(CanvasGfx).line_9t8458_k$ = function (x0, y0, x1, y1, width, color) {
    this.c_1.strokeStyle = css(color);
    this.c_1.lineWidth = width;
    this.c_1.lineCap = 'round';
    this.c_1.beginPath();
    this.c_1.moveTo(x0, y0);
    this.c_1.lineTo(x1, y1);
    this.c_1.stroke();
  };
  protoOf(CanvasGfx).arc_5txd9y_k$ = function (x, y, r, width, from, sweep, color) {
    this.c_1.strokeStyle = css(color);
    this.c_1.lineWidth = width;
    this.c_1.lineCap = 'butt';
    this.c_1.beginPath();
    this.c_1.arc(x, y, r, (from - 90) * get_PI() / 180, (from - 90 + sweep) * get_PI() / 180);
    this.c_1.stroke();
  };
  protoOf(CanvasGfx).text_ueigit_k$ = function (s, x, y, size, color, align) {
    this.c_1.fillStyle = css(color);
    this.c_1.font = '700 ' + size + 'px "Trebuchet MS", "Segoe UI", system-ui, sans-serif';
    this.c_1.textAlign = align < 0 ? 'left' : align > 0 ? 'right' : 'center';
    this.c_1.fillText(s, x, y);
  };
  protoOf(CanvasGfx).night_6dhu15_k$ = function (x, y, r, strength, at) {
    if (dark(this, x, y, r, strength, at))
      return Unit_instance;
    var far = 4000.0;
    var tmp = r * 0.55;
    // Inline function 'kotlin.comparisons.maxOf' call
    var tmp$ret$0 = Math.max(r, 0.01);
    var g = this.c_1.createRadialGradient(x, y, tmp, x, y, tmp$ret$0);
    g.addColorStop(0.0, 'rgba(6,6,20,0)');
    g.addColorStop(0.6, 'rgba(6,6,20,' + strength * 0.55 + ')');
    g.addColorStop(1.0, 'rgba(6,6,20,' + strength + ')');
    this.c_1.fillStyle = g;
    if (at == null) {
      this.c_1.fillRect(x - far, y - far, 2 * far, 2 * far);
      return Unit_instance;
    }
    this.c_1.beginPath();
    var nestedLast = at.length - 1 | 0;
    var inductionVariable = 0;
    var last = getProgressionLastElement(0, nestedLast, 4);
    if (inductionVariable <= last)
      do {
        var i = inductionVariable;
        inductionVariable = inductionVariable + 4 | 0;
        this.c_1.rect(at[i], at[i + 1 | 0], at[i + 2 | 0], at[i + 3 | 0]);
      }
       while (!(i === last));
    this.c_1.fill();
  };
  function lantern$factory() {
    return getPropertyCallableRef('lantern', 1, KProperty1, function (receiver) {
      return _get_lantern__8nyfkb(receiver);
    }, null);
  }
  function Math_0() {
  }
  protoOf(Math_0).round_rfxvx2_k$ = function (x) {
    // Inline function 'kotlin.math.floor' call
    var x_0 = x + 0.5;
    var tmp$ret$0 = Math.floor(x_0);
    return numberToInt(tmp$ret$0);
  };
  var Math_instance;
  function Math_getInstance() {
    return Math_instance;
  }
  //region block: post-declaration
  protoOf(InternalHashMap).containsAllEntries_m9iqdx_k$ = containsAllEntries;
  protoOf(MlpTurnModel).best$default_985pos_k$ = best$default;
  protoOf(Button).get_runs_wotxg1_k$ = get_runs;
  protoOf(Button).has_b7tqee_k$ = has;
  protoOf(Button).get_midX_woqhcp_k$ = get_midX;
  protoOf(Button).get_midY_woqhcq_k$ = get_midY;
  protoOf(Plate).has_b7tqee_k$ = has;
  protoOf(Plate).get_midX_woqhcp_k$ = get_midX;
  protoOf(Plate).get_midY_woqhcq_k$ = get_midY;
  protoOf(Target).get_runs_wotxg1_k$ = get_runs;
  protoOf(Target).has_b7tqee_k$ = has;
  protoOf(Target).get_midX_woqhcp_k$ = get_midX;
  protoOf(Target).get_midY_woqhcq_k$ = get_midY;
  protoOf(Sun).has_b7tqee_k$ = has;
  protoOf(Sun).get_midX_woqhcp_k$ = get_midX;
  protoOf(Sun).get_midY_woqhcq_k$ = get_midY;
  defineProp(protoOf(Run), 'marks', protoOf(Run).get_marks_iv3db1_k$);
  defineProp(protoOf(Run), 'won', protoOf(Run).get_won_18it3n_k$);
  defineProp(protoOf(Run), 'over', protoOf(Run).get_over_wos10d_k$);
  defineProp(protoOf(Run), 'world', protoOf(Run).get_world_j0u92h_k$);
  protoOf(CanvasGfx).night$default_x0gdbm_k$ = night$default;
  //endregion
  //region block: init
  Unit_instance = new Unit();
  IntCompanionObject_instance = new IntCompanionObject();
  DoubleCompanionObject_instance = new DoubleCompanionObject();
  _stableSortingIsSupported = null;
  Companion_instance_0 = new Companion_0();
  PI = 3.141592653589793;
  Companion_instance_3 = new Companion_3();
  Companion_instance_5 = new Companion_5();
  Companion_instance_6 = new Companion_6();
  Companion_instance_7 = new Companion_7();
  EmptyIterator_instance = new EmptyIterator();
  EmptySequence_instance = new EmptySequence();
  NaturalOrderComparator_instance = new NaturalOrderComparator();
  Companion_instance_11 = new Companion_11();
  UNINITIALIZED_VALUE_instance = new UNINITIALIZED_VALUE();
  Companion_instance_12 = new Companion_12();
  Companion_instance_14 = new Companion_14();
  Companion_instance_16 = new Companion_16();
  Companion_instance_17 = new Companion_17();
  UP = 0;
  RIGHT = 1;
  DOWN = 2;
  LEFT = 3;
  SOLID = 0;
  FLOOR = 1;
  GAP = 2;
  Companion_instance_18 = new Companion_18();
  Companion_instance_19 = new Companion_19();
  Companion_instance_23 = new Companion_23();
  Companion_instance_24 = new Companion_24();
  Math_instance = new Math_0();
  //endregion
  //region block: exports
  function $jsExportAll$(_) {
    var $com = _.com || (_.com = {});
    var $com$davidsnake = $com.davidsnake || ($com.davidsnake = {});
    var $com$davidsnake$game = $com$davidsnake.game || ($com$davidsnake.game = {});
    var $com$davidsnake$game$web = $com$davidsnake$game.web || ($com$davidsnake$game.web = {});
    $com$davidsnake$game$web.Show = Show;
    $com$davidsnake$game$web.Run = Run;
    $com$davidsnake$game$web.knobs = knobs;
    $com$davidsnake$game$web.soundNames = soundNames;
    $com$davidsnake$game$web.soundRate = soundRate;
    $com$davidsnake$game$web.soundSamples = soundSamples;
  }
  $jsExportAll$(_);
  //endregion
  return _;
}));
